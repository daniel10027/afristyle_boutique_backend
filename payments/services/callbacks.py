from __future__ import annotations

from typing import Dict, Any

from payments.models import Payment, PaymentProvider
from payments.services.gateways import (
    OrangeMoneyGateway,
    MTNMobileMoneyGateway,
    WaveGateway,
    CardGateway,
    CashOnDeliveryGateway,
)




def handle_orange_money_callback(data: Dict[str, Any]) -> Payment:
    gateway = OrangeMoneyGateway()
    return gateway.handle_callback(data)


def handle_mtn_mobile_money_callback(data: Dict[str, Any]) -> Payment:
    gateway = MTNMobileMoneyGateway()
    return gateway.handle_callback(data)


def handle_wave_callback(data: Dict[str, Any]) -> Payment:
    gateway = WaveGateway()
    return gateway.handle_callback(data)


def handle_card_callback(data: Dict[str, Any]) -> Payment:
    gateway = CardGateway()
    return gateway.handle_callback(data)


def handle_cash_on_delivery_update(data: Dict[str, Any]) -> Payment:
    gateway = CashOnDeliveryGateway()
    return gateway.handle_callback(data)
