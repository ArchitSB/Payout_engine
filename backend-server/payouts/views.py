import uuid

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from payouts.serializers import PayoutRequestSerializer
from payouts.services import create_payout, get_dashboard, get_payout_history


class PayoutCreateAPIView(APIView):
    def post(self, request):
        idempotency_key = request.headers.get("Idempotency-Key")
        if not idempotency_key:
            return Response(
                {"error": "Missing Idempotency-Key header."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            uuid.UUID(idempotency_key)
        except ValueError:
            return Response(
                {"error": "Idempotency-Key must be a valid UUID."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = PayoutRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        body, status_code = create_payout(
            merchant_id=serializer.validated_data["merchant_id"],
            bank_account_id=serializer.validated_data["bank_account_id"],
            amount_paise=serializer.validated_data["amount_paise"],
            idempotency_key=idempotency_key,
        )
        return Response(body, status=status_code)


class MerchantDashboardAPIView(APIView):
    def get(self, request, merchant_id: int):
        data = get_dashboard(merchant_id)
        return Response(data, status=status.HTTP_200_OK)


class MerchantPayoutHistoryAPIView(APIView):
    def get(self, request, merchant_id: int):
        data = get_payout_history(merchant_id)
        return Response({"merchant_id": merchant_id, "payouts": data}, status=status.HTTP_200_OK)
