from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Merchant(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.name} ({self.id})"


class BankAccount(models.Model):
    merchant = models.ForeignKey(Merchant, on_delete=models.CASCADE, related_name="bank_accounts")
    account_holder_name = models.CharField(max_length=255)
    account_number_masked = models.CharField(max_length=32)
    ifsc = models.CharField(max_length=11)
    is_default = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["merchant"],
                condition=Q(is_default=True),
                name="unique_default_bank_account_per_merchant",
            )
        ]
        indexes = [
            models.Index(fields=["merchant", "is_default"]),
        ]

    def __str__(self) -> str:
        return f"{self.merchant_id} - {self.account_number_masked}"


class LedgerEntry(models.Model):
    class EntryType(models.TextChoices):
        CREDIT = "credit", "Credit"
        HOLD = "hold", "Hold"
        DEBIT = "debit", "Debit"
        RELEASE = "release", "Release"

    merchant = models.ForeignKey(Merchant, on_delete=models.CASCADE, related_name="ledger_entries")
    type = models.CharField(max_length=16, choices=EntryType.choices)
    amount_paise = models.BigIntegerField(validators=[MinValueValidator(1)])
    reference_id = models.CharField(max_length=128, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["merchant", "type", "created_at"]),
            models.Index(fields=["merchant", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.type} {self.amount_paise} ({self.reference_id})"


class Payout(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    merchant = models.ForeignKey(Merchant, on_delete=models.CASCADE, related_name="payouts")
    bank_account = models.ForeignKey(BankAccount, on_delete=models.PROTECT, related_name="payouts")
    amount_paise = models.BigIntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    attempts = models.PositiveIntegerField(default=0)
    idempotency_key = models.CharField(max_length=64, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["merchant", "status", "created_at"]),
            models.Index(fields=["status", "updated_at"]),
            models.Index(fields=["merchant", "idempotency_key"]),
        ]

    @staticmethod
    def _allowed_transitions() -> dict[str, set[str]]:
        return {
            Payout.Status.PENDING: {Payout.Status.PROCESSING},
            Payout.Status.PROCESSING: {Payout.Status.COMPLETED, Payout.Status.FAILED},
            Payout.Status.COMPLETED: set(),
            Payout.Status.FAILED: set(),
        }

    def transition_to(self, new_status: str) -> None:
        allowed_next = self._allowed_transitions().get(self.status, set())
        if new_status not in allowed_next:
            raise ValidationError(
                f"Illegal payout status transition: {self.status} -> {new_status}."
            )

        self.status = new_status
        if new_status in {Payout.Status.COMPLETED, Payout.Status.FAILED}:
            self.processed_at = timezone.now()

    def __str__(self) -> str:
        return f"Payout {self.id} ({self.status})"


class IdempotencyKey(models.Model):
    merchant = models.ForeignKey(Merchant, on_delete=models.CASCADE, related_name="idempotency_keys")
    key = models.CharField(max_length=64)
    response_body = models.JSONField()
    status_code = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=["merchant", "key", "created_at"]),
            models.Index(fields=["merchant", "expires_at"]),
        ]

    def clean(self) -> None:
        if self.created_at and self.expires_at <= self.created_at:
            raise ValidationError("expires_at must be after created_at")

    def __str__(self) -> str:
        return f"IdempotencyKey({self.merchant_id}, {self.key})"
