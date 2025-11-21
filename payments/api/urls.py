from __future__ import annotations

from django.urls import path

from payments.api.views import (
    PaymentListView,
    PaymentDetailView,
    PaymentInitView,
    orange_money_callback_view,
    mtn_mobile_money_callback_view,
    wave_callback_view,
    card_callback_view,
    cash_on_delivery_update_view,
)

urlpatterns = [
    path("", PaymentListView.as_view(), name="payments-list"),
    path("<int:pk>/", PaymentDetailView.as_view(), name="payments-detail"),
    path("init/", PaymentInitView.as_view(), name="payments-init"),

    # Webhooks / callbacks
    path("callbacks/orange-money/", orange_money_callback_view, name="payments-om-callback"),
    path("callbacks/mtn-mobile-money/", mtn_mobile_money_callback_view, name="payments-mtn-callback"),
    path("callbacks/wave/", wave_callback_view, name="payments-wave-callback"),
    path("callbacks/card/", card_callback_view, name="payments-card-callback"),
    path(
        "callbacks/cash-on-delivery/",
        cash_on_delivery_update_view,
        name="payments-cod-update",
    ),
]
