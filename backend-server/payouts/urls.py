from django.urls import path

from payouts.views import MerchantDashboardAPIView, MerchantPayoutHistoryAPIView, PayoutCreateAPIView

urlpatterns = [
    path("payouts/", PayoutCreateAPIView.as_view(), name="payout-create"),
    path("payouts/history/<int:merchant_id>/", MerchantPayoutHistoryAPIView.as_view(), name="payout-history"),
    path("dashboard/<int:merchant_id>/", MerchantDashboardAPIView.as_view(), name="merchant-dashboard"),
]
