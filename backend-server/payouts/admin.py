from django.contrib import admin

from payouts.models import BankAccount, IdempotencyKey, LedgerEntry, Merchant, Payout


@admin.register(Merchant)
class MerchantAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "created_at")
    search_fields = ("name", "email")


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ("id", "merchant", "account_holder_name", "account_number_masked", "ifsc", "is_default")
    list_filter = ("is_default",)
    search_fields = ("account_number_masked", "ifsc", "account_holder_name")


@admin.register(LedgerEntry)
class LedgerEntryAdmin(admin.ModelAdmin):
    list_display = ("id", "merchant", "type", "amount_paise", "reference_id", "created_at")
    list_filter = ("type",)
    search_fields = ("reference_id",)


@admin.register(Payout)
class PayoutAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "merchant",
        "bank_account",
        "amount_paise",
        "status",
        "attempts",
        "idempotency_key",
        "created_at",
        "processed_at",
    )
    list_filter = ("status",)
    search_fields = ("idempotency_key",)


@admin.register(IdempotencyKey)
class IdempotencyKeyAdmin(admin.ModelAdmin):
    list_display = ("id", "merchant", "key", "status_code", "created_at", "expires_at")
    search_fields = ("key",)
