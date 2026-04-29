from rest_framework import serializers

from payouts.models import Payout


class PayoutRequestSerializer(serializers.Serializer):
    merchant_id = serializers.IntegerField(min_value=1)
    bank_account_id = serializers.IntegerField(min_value=1)
    amount_paise = serializers.IntegerField(min_value=1)


class PayoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payout
        fields = [
            "id",
            "merchant_id",
            "bank_account_id",
            "amount_paise",
            "status",
            "attempts",
            "idempotency_key",
            "created_at",
            "updated_at",
            "processed_at",
        ]
