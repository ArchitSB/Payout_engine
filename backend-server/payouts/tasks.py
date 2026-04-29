from __future__ import annotations

import random
import uuid

from celery import shared_task
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from payouts.models import LedgerEntry, Payout


MAX_ATTEMPTS = 3
PROCESSING_TIMEOUT_SECONDS = 30


@shared_task
def process_pending_payouts(batch_size: int = 100) -> int:
    payout_ids = list(
        Payout.objects.filter(status=Payout.Status.PENDING)
        .order_by("created_at")
        .values_list("id", flat=True)[:batch_size]
    )

    for payout_id in payout_ids:
        _move_pending_to_processing(payout_id)

    processing_ids = list(
        Payout.objects.filter(status=Payout.Status.PROCESSING).values_list("id", flat=True)
    )

    for payout_id in processing_ids:
        _finish_or_retry_processing(payout_id)

    return len(payout_ids)


def _move_pending_to_processing(payout_id: int) -> None:
    with transaction.atomic():
        payout = Payout.objects.select_for_update().filter(id=payout_id).first()
        if payout is None or payout.status != Payout.Status.PENDING:
            return

        payout.transition_to(Payout.Status.PROCESSING)
        payout.save(update_fields=["status", "updated_at"])


def _finish_or_retry_processing(payout_id: int) -> None:
    now = timezone.now()
    with transaction.atomic():
        payout = Payout.objects.select_for_update().filter(id=payout_id).first()
        if payout is None or payout.status != Payout.Status.PROCESSING:
            return

        elapsed = (now - payout.updated_at).total_seconds()
        if elapsed > PROCESSING_TIMEOUT_SECONDS:
            payout.attempts += 1
            if payout.attempts >= MAX_ATTEMPTS:
                _mark_failed_and_release_locked(payout)
            else:
                payout.save(update_fields=["attempts", "updated_at"])
                process_pending_payouts.apply_async(countdown=2 ** payout.attempts)
            return

        outcome = random.random()
        if outcome < 0.7:
            try:
                payout.transition_to(Payout.Status.COMPLETED)
            except ValidationError:
                return

            payout.save(update_fields=["status", "processed_at", "updated_at"])

            LedgerEntry.objects.create(
                merchant=payout.merchant,
                type=LedgerEntry.EntryType.DEBIT,
                amount_paise=payout.amount_paise,
                reference_id=f"payout:{payout.id}:debit:{uuid.uuid4().hex}",
            )
            LedgerEntry.objects.create(
                merchant=payout.merchant,
                type=LedgerEntry.EntryType.RELEASE,
                amount_paise=payout.amount_paise,
                reference_id=f"payout:{payout.id}:release:{uuid.uuid4().hex}",
            )
            return
        if outcome < 0.9:
            _mark_failed_and_release_locked(payout)
            return

        # 10%: intentionally stay stuck in processing for timeout/retry handling.
        return


def _mark_completed_and_debit_locked(payout: Payout) -> None:
    try:
        payout.transition_to(Payout.Status.COMPLETED)
    except ValidationError:
        return

    payout.save(update_fields=["status", "processed_at", "updated_at"])

    LedgerEntry.objects.create(
        merchant=payout.merchant,
        type=LedgerEntry.EntryType.DEBIT,
        amount_paise=payout.amount_paise,
        reference_id=f"payout:{payout.id}:debit:{uuid.uuid4().hex}",
    )
    LedgerEntry.objects.create(
        merchant=payout.merchant,
        type=LedgerEntry.EntryType.RELEASE,
        amount_paise=payout.amount_paise,
        reference_id=f"payout:{payout.id}:release:{uuid.uuid4().hex}",
    )


def _mark_failed_and_release_locked(payout: Payout) -> None:
    try:
        payout.transition_to(Payout.Status.FAILED)
    except ValidationError:
        return

    payout.save(update_fields=["status", "processed_at", "updated_at", "attempts"])

    LedgerEntry.objects.create(
        merchant=payout.merchant,
        type=LedgerEntry.EntryType.RELEASE,
        amount_paise=payout.amount_paise,
        reference_id=f"payout:{payout.id}:release:{uuid.uuid4().hex}",
    )
