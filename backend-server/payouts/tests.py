from __future__ import annotations

import threading
import uuid
from unittest.mock import patch

from django.db import connection
from django.test import TransactionTestCase
from django.urls import reverse
from rest_framework.test import APIClient

from payouts.models import BankAccount, IdempotencyKey, LedgerEntry, Merchant, Payout
from payouts.services import get_balances
from payouts.tasks import process_pending_payouts


class PayoutEngineTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        self.client = APIClient()
        self.merchant = Merchant.objects.create(name="Merchant One", email="merchant.one@example.com")
        self.bank_account = BankAccount.objects.create(
            merchant=self.merchant,
            account_holder_name="Merchant One",
            account_number_masked="XXXXXX1234",
            ifsc="HDFC0001234",
            is_default=True,
        )
        LedgerEntry.objects.create(
            merchant=self.merchant,
            type=LedgerEntry.EntryType.CREDIT,
            amount_paise=10000,
            reference_id="seed-credit-1",
        )

    def _post_payout(self, idempotency_key: str, amount_paise: int = 6000):
        return self.client.post(
            reverse("payout-create"),
            data={
                "merchant_id": self.merchant.id,
                "bank_account_id": self.bank_account.id,
                "amount_paise": amount_paise,
            },
            format="json",
            HTTP_IDEMPOTENCY_KEY=idempotency_key,
        )

    def test_concurrency_allows_only_one_payout_for_same_balance_window(self):
        if connection.vendor == "sqlite":
            self.skipTest("SQLite does not provide select_for_update row-lock semantics for this test.")

        barrier = threading.Barrier(2)
        responses = []

        def fire_request(key: str):
            client = APIClient()
            barrier.wait()
            response = client.post(
                reverse("payout-create"),
                data={
                    "merchant_id": self.merchant.id,
                    "bank_account_id": self.bank_account.id,
                    "amount_paise": 6000,
                },
                format="json",
                HTTP_IDEMPOTENCY_KEY=key,
            )
            responses.append(response.status_code)

        t1 = threading.Thread(target=fire_request, args=(str(uuid.uuid4()),))
        t2 = threading.Thread(target=fire_request, args=(str(uuid.uuid4()),))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        self.assertEqual(responses.count(201), 1)
        self.assertEqual(responses.count(400), 1)

    def test_idempotency_duplicate_request_returns_exact_same_response(self):
        idem_key = str(uuid.uuid4())
        first = self._post_payout(idem_key, amount_paise=6000)
        second = self._post_payout(idem_key, amount_paise=6000)

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 201)
        self.assertEqual(first.json(), second.json())
        self.assertEqual(Payout.objects.count(), 1)
        self.assertEqual(IdempotencyKey.objects.filter(merchant=self.merchant, key=idem_key).count(), 1)

    @patch("payouts.tasks.random.random", return_value=0.85)
    def test_failed_payout_returns_funds(self, _random_value):
        idem_key = str(uuid.uuid4())
        response = self._post_payout(idem_key, amount_paise=6000)
        self.assertEqual(response.status_code, 201)

        process_pending_payouts()
        process_pending_payouts()

        payout = Payout.objects.get()
        self.assertEqual(payout.status, Payout.Status.FAILED)

        balances = get_balances(self.merchant.id)
        self.assertEqual(balances["available_balance"], 10000)
        self.assertEqual(balances["held_balance"], 0)
        self.assertEqual(
            LedgerEntry.objects.filter(type=LedgerEntry.EntryType.RELEASE, merchant=self.merchant).count(),
            1,
        )

    @patch("payouts.tasks.random.random", return_value=0.5)
    def test_completed_payout_debits_and_releases_hold(self, _random_value):
        idem_key = str(uuid.uuid4())
        response = self._post_payout(idem_key, amount_paise=6000)
        self.assertEqual(response.status_code, 201)

        process_pending_payouts()
        process_pending_payouts()

        payout = Payout.objects.get()
        self.assertEqual(payout.status, Payout.Status.COMPLETED)

        balances = get_balances(self.merchant.id)
        self.assertEqual(balances["held_balance"], 0)

        entries = list(
            LedgerEntry.objects.filter(merchant=self.merchant)
            .order_by("created_at")
            .values_list("type", flat=True)
        )
        self.assertEqual(entries, ["credit", "hold", "debit", "release"])
