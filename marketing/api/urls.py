from __future__ import annotations

from django.urls import path

from marketing.api.views import (
    PromotionListView,
    CouponListView,
    PromotionQuoteView,
    CouponValidateView,
)

urlpatterns = [
    path("promotions/", PromotionListView.as_view(), name="marketing-promotions-list"),
    path("promotions/quote/", PromotionQuoteView.as_view(), name="marketing-promotions-quote"),
    path("coupons/", CouponListView.as_view(), name="marketing-coupons-list"),
    path("coupons/validate/", CouponValidateView.as_view(), name="marketing-coupons-validate"),
]
