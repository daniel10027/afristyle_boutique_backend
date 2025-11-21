from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Dict, Any

from django.utils.crypto import get_random_string

from orders.models import Order
from payments.models import Payment, PaymentProvider, PaymentStatus


@dataclass
class PaymentInitResult:
    payment: Payment
    redirect_url: str | None = None       # Pour les paiements web (carte, Wave web, etc.)
    instructions: dict | None = None      # Pour les paiements USSD / mobile money
    provider_payload: dict | None = None  # Payload envoyé au provider (si besoin)


class PaymentGateway(Protocol):
    """
    Interface commune pour les providers de paiement.
    """

    def initiate_payment(self, order: Order, payment: Payment) -> PaymentInitResult:
        ...

    def handle_callback(self, data: Dict[str, Any]) -> Payment:
        ...


def generate_payment_reference(order: Order) -> str:
    """
    Génère une référence de paiement unique basée sur l'ID de la commande.
    """
    suffix = get_random_string(8).upper()
    return f"PAY-{order.id}-{suffix}"


class BaseMobileMoneyGateway:
    """
    Base pour Orange Money / MTN Money / Wave.

    Dans un vrai projet, on implémentera ici les appels HTTP vers l'API du provider.
    """

    provider: PaymentProvider

    def initiate_payment(self, order: Order, payment: Payment) -> PaymentInitResult:
        # Pseudo implémentation pour le squelette.
        instructions = {
            "message": "Veuillez confirmer le paiement sur votre mobile.",
            "provider": self.provider,
        }
        return PaymentInitResult(payment=payment, instructions=instructions)

    def handle_callback(self, data: Dict[str, Any]) -> Payment:
        """
        Traite le callback du provider Mobile Money.

        On s'attend à recevoir au minimum :
        - reference : référence interne AfriStyle
        - status : "success" | "failed"
        - transaction_id : référence côté provider
        """
        reference = data.get("reference")
        status = data.get("status")  # success / failed
        external_ref = data.get("transaction_id")

        if not reference:
            raise ValueError("Référence de paiement manquante dans le callback.")

        try:
            payment = Payment.objects.get(reference=reference)
        except Payment.DoesNotExist:
            raise ValueError(f"Aucun paiement trouvé pour la référence {reference}")

        payment.external_reference = external_ref
        payment.raw_response = data

        if status == "success":
            payment.status = PaymentStatus.SUCCESS
            # On met la commande à jour (données de paiement)
            payment.order.payment_data = data
            payment.order.save(update_fields=["payment_data"])
        else:
            payment.status = PaymentStatus.FAILED

        payment.save(update_fields=["external_reference", "raw_response", "status", "updated_at"])
        return payment


class OrangeMoneyGateway(BaseMobileMoneyGateway):
    provider = PaymentProvider.ORANGE_MONEY


class MTNMobileMoneyGateway(BaseMobileMoneyGateway):
    provider = PaymentProvider.MTN_MOBILE_MONEY


class WaveGateway(BaseMobileMoneyGateway):
    provider = PaymentProvider.WAVE


class CardGateway:
    """
    Gateway pour paiements par carte bancaire (via un PSP).
    """

    provider = PaymentProvider.CARD

    def initiate_payment(self, order: Order, payment: Payment) -> PaymentInitResult:
        # Ici, on générerait une URL de redirection vers la page de paiement du PSP.
        redirect_url = f"https://psp.afristyle.ci/pay/{payment.reference}"
        return PaymentInitResult(payment=payment, redirect_url=redirect_url)

    def handle_callback(self, data: Dict[str, Any]) -> Payment:
        reference = data.get("reference")
        status = data.get("status")
        external_ref = data.get("transaction_id")

        if not reference:
            raise ValueError("Référence de paiement manquante dans le callback.")

        try:
            payment = Payment.objects.get(reference=reference)
        except Payment.DoesNotExist:
            raise ValueError(f"Aucun paiement trouvé pour la référence {reference}")

        payment.external_reference = external_ref
        payment.raw_response = data

        if status == "success":
            payment.status = PaymentStatus.SUCCESS
            payment.order.payment_data = data
            payment.order.save(update_fields=["payment_data"])
        else:
            payment.status = PaymentStatus.FAILED

        payment.save(update_fields=["external_reference", "raw_response", "status", "updated_at"])
        return payment


class CashOnDeliveryGateway:
    """
    Gateway pour paiement à la livraison.
    """

    provider = PaymentProvider.CASH_ON_DELIVERY

    def initiate_payment(self, order: Order, payment: Payment) -> PaymentInitResult:
        # Pas de redirection, pas d'appel externe, juste un statut pending.
        instructions = {
            "message": "Vous réglerez votre commande à la livraison.",
        }
        return PaymentInitResult(payment=payment, instructions=instructions)

    def handle_callback(self, data: Dict[str, Any]) -> Payment:
        """
        Callback interne (livreur / back-office) pour mettre à jour l'état du paiement.
        """
        reference = data.get("reference")
        status = data.get("status")  # ex: delivered_and_paid / cancelled

        if not reference:
            raise ValueError("Référence de paiement manquante dans le callback.")

        try:
            payment = Payment.objects.get(reference=reference)
        except Payment.DoesNotExist:
            raise ValueError(f"Aucun paiement trouvé pour la référence {reference}")

        payment.raw_response = data

        if status == "delivered_and_paid":
            payment.status = PaymentStatus.SUCCESS
        elif status == "cancelled":
            payment.status = PaymentStatus.CANCELLED
        else:
            # Statut inconnu : on ne change rien mais on garde le payload.
            pass

        payment.save(update_fields=["raw_response", "status", "updated_at"])
        return payment


def get_gateway(provider: PaymentProvider) -> PaymentGateway:
    """
    Fabrique qui retourne la gateway adaptée au provider demandé.
    """
    if provider == PaymentProvider.ORANGE_MONEY:
        return OrangeMoneyGateway()
    if provider == PaymentProvider.MTN_MOBILE_MONEY:
        return MTNMobileMoneyGateway()
    if provider == PaymentProvider.WAVE:
        return WaveGateway()
    if provider == PaymentProvider.CARD:
        return CardGateway()
    if provider == PaymentProvider.CASH_ON_DELIVERY:
        return CashOnDeliveryGateway()
    raise ValueError(f"Provider inconnu : {provider}")
