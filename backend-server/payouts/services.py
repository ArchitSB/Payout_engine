from datetime import timedelta
from typing import Any
import logging
import uuid

from django.db import transaction
from django.db.models import Sum, Value
from django.db.models.functions import Coalesce
from django.http import Http404
from django.utils import timezone

from payouts.models import BankAccount, IdempotencyKey, LedgerEntry, Merchant, Payout


IDEMPOTENCY_WINDOW_HOURS = 24
logger = logging.getLogger(__name__)


def _ledger_amount_by_type(merchant_id: int) -> dict[str, int]:
    rows = (
        LedgerEntry.objects.filter(merchant_id=merchant_id)
        .values("type")
        .annotate(total=Coalesce(Sum("amount_paise"), Value(0)))
    )
    by_type = {entry["type"]: int(entry["total"]) for entry in rows}
    return {
        LedgerEntry.EntryType.CREDIT: by_type.get(LedgerEntry.EntryType.CREDIT, 0),
        LedgerEntry.EntryType.HOLD: by_type.get(LedgerEntry.EntryType.HOLD, 0),
        LedgerEntry.EntryType.DEBIT: by_type.get(LedgerEntry.EntryType.DEBIT, 0),
        LedgerEntry.EntryType.RELEASE: by_type.get(LedgerEntry.EntryType.RELEASE, 0),
    }


def get_balances(merchant_id: int) -> dict[str, int]:
    by_type = _ledger_amount_by_type(merchant_id)

    total_credits = by_type[LedgerEntry.EntryType.CREDIT]
    total_holds = by_type[LedgerEntry.EntryType.HOLD]
    total_debits = by_type[LedgerEntry.EntryType.DEBIT]
    total_releases = by_type[LedgerEntry.EntryType.RELEASE]

    available_balance = total_credits - total_holds - total_debits + total_releases
    held_balance = total_holds - total_releases

    if available_balance < 0:
        logger.critical(
            "Ledger invariant broken for merchant_id=%s: available_balance=%s, "
            "credits=%s, holds=%s, debits=%s, releases=%s",
            merchant_id,
            available_balance,
            total_credits,
            total_holds,
            total_debits,
            total_releases,
        )
        raise RuntimeError("Ledger invariant broken: available balance cannot be negative.")

    return {
        "available_balance": available_balance,
        "held_balance": held_balance,
    }


def _payout_response(payout: Payout) -> dict[str, Any]:
    return {
        "payout_id": payout.id,
        "merchant_id": payout.merchant_id,
        "bank_account_id": payout.bank_account_id,
        "amount_paise": payout.amount_paise,
        "status": payout.status,
        "attempts": payout.attempts,
        "idempotency_key": payout.idempotency_key,
        "created_at": payout.created_at.isoformat(),
        "updated_at": payout.updated_at.isoformat(),
        "processed_at": payout.processed_at.isoformat() if payout.processed_at else None,
    }


def create_payout(
    *,
    merchant_id: int,
    bank_account_id: int,
    amount_paise: int,
    idempotency_key: str,
) -> tuple[dict[str, Any], int]:
    now = timezone.now()
    expires_at = now + timedelta(hours=IDEMPOTENCY_WINDOW_HOURS)

    with transaction.atomic():
        # Merchant row lock serializes payout requests per merchant, preventing double-spends.
        merchant = Merchant.objects.select_for_update().filter(id=merchant_id).first()
        if merchant is None:
            raise Http404("Merchant not found")

        existing_key = (
            IdempotencyKey.objects.select_for_update()
            .filter(merchant=merchant, key=idempotency_key, expires_at__gt=now)
            .order_by("-created_at")
            .first()
        )
        if existing_key:
            return existing_key.response_body, existing_key.status_code

        bank_account = BankAccount.objects.filter(id=bank_account_id, merchant=merchant).first()
        if bank_account is None:
            response_body = {"error": "Invalid bank account for merchant."}
            status_code = 400
            IdempotencyKey.objects.create(
                merchant=merchant,
                key=idempotency_key,
                response_body=response_body,
                status_code=status_code,
                expires_at=expires_at,
            )
            return response_body, status_code

        balances = get_balances(merchant.id)
        if balances["available_balance"] < amount_paise:
            response_body = {
                "error": "Insufficient available balance.",
                "available_balance": balances["available_balance"],
                "held_balance": balances["held_balance"],
            }
            status_code = 400
            IdempotencyKey.objects.create(
                merchant=merchant,
                key=idempotency_key,
                response_body=response_body,
                status_code=status_code,
                expires_at=expires_at,
            )
            return response_body, status_code

        payout = Payout.objects.create(
            merchant=merchant,
            bank_account=bank_account,
            amount_paise=amount_paise,
            status=Payout.Status.PENDING,
            idempotency_key=idempotency_key,
        )

        LedgerEntry.objects.create(
            merchant=merchant,
            type=LedgerEntry.EntryType.HOLD,
            amount_paise=amount_paise,
            reference_id=f"payout:{payout.id}:hold:{uuid.uuid4().hex}",
        )

        response_body = {
            "message": "Payout request accepted.",
            "payout": _payout_response(payout),
        }
        status_code = 201

        IdempotencyKey.objects.create(
            merchant=merchant,
            key=idempotency_key,
            response_body=response_body,
            status_code=status_code,
            expires_at=expires_at,
        )

        return response_body, status_code


def get_dashboard(merchant_id: int) -> dict[str, Any]:
    merchant = Merchant.objects.filter(id=merchant_id).first()
    if merchant is None:
        raise Http404("Merchant not found")

    balances = get_balances(merchant_id)
    recent_ledger = list(
        LedgerEntry.objects.filter(merchant=merchant)
        .order_by("-created_at")
        .values("id", "type", "amount_paise", "reference_id", "created_at")[:10]
    )
    recent_payouts = list(
        Payout.objects.filter(merchant=merchant)
        .order_by("-created_at")
        .values(
            "id",
            "amount_paise",
            "status",
            "attempts",
            "idempotency_key",
            "created_at",
            "updated_at",
            "processed_at",
            "bank_account_id",
        )[:10]
    )

    return {
        "merchant_id": merchant_id,
        "available_balance": balances["available_balance"],
        "held_balance": balances["held_balance"],
        "recent_ledger": recent_ledger,
        "recent_payouts": recent_payouts,
    }


def get_payout_history(merchant_id: int) -> list[dict[str, Any]]:
    if not Merchant.objects.filter(id=merchant_id).exists():
        raise Http404("Merchant not found")

    return list(
        Payout.objects.filter(merchant_id=merchant_id)
        .order_by("-created_at")
        .values(
            "id",
            "amount_paise",
            "status",
            "attempts",
            "idempotency_key",
            "created_at",
            "updated_at",
            "processed_at",
            "bank_account_id",
        )
    )
