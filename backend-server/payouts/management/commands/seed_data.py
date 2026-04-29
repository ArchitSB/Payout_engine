from django.core.management.base import BaseCommand
from django.db import transaction

from payouts.models import BankAccount, LedgerEntry, Merchant


class Command(BaseCommand):
    help = "Seed merchants, bank accounts, and initial ledger credits for payout engine testing."

    @transaction.atomic
    def handle(self, *args, **options):
        merchants_payload = [
            ("Acme Stores", "acme@example.com", "XXXXXX1001", "HDFC0001001", 250000),
            ("Beta Retail", "beta@example.com", "XXXXXX2002", "ICIC0002002", 180000),
            ("Crown Foods", "crown@example.com", "XXXXXX3003", "SBIN0003003", 320000),
        ]

        for name, email, masked_account, ifsc, credit_amount in merchants_payload:
            merchant, _ = Merchant.objects.get_or_create(
                email=email,
                defaults={"name": name},
            )

            BankAccount.objects.get_or_create(
                merchant=merchant,
                account_number_masked=masked_account,
                ifsc=ifsc,
                defaults={
                    "account_holder_name": name,
                    "is_default": True,
                },
            )

            if not LedgerEntry.objects.filter(
                merchant=merchant,
                type=LedgerEntry.EntryType.CREDIT,
                reference_id=f"seed-credit-{merchant.id}",
            ).exists():
                LedgerEntry.objects.create(
                    merchant=merchant,
                    type=LedgerEntry.EntryType.CREDIT,
                    amount_paise=credit_amount,
                    reference_id=f"seed-credit-{merchant.id}",
                )

        self.stdout.write(self.style.SUCCESS("Seed data created/verified successfully."))
