import requests
from django.conf import settings
from payments.models import PaymentStatus
from payments.services.gateways import BaseMobileMoneyGateway


class OrangeMoneyService(BaseMobileMoneyGateway):
    """
    Service d'intégration Orange Money Côte d'Ivoire
    """

    def __init__(self):
        self.api_key = settings.ORANGE_MONEY_API_KEY
        self.merchant_code = settings.ORANGE_MONEY_MERCHANT_CODE
        self.base_url = getattr(settings, 'ORANGE_MONEY_BASE_URL',
                                'https://api.orange.com/orange-money-webpay/cm/v1')

    def initiate_payment(self, order, payment):
        """
        Initie un paiement Orange Money
        """
        headers = {
            "Authorization": f"Bearer {self._get_access_token()}",
            "Content-Type": "application/json"
        }

        payload = {
            "merchant_key": self.merchant_code,
            "currency": "XOF",
            "order_id": payment.reference,
            "amount": str(int(payment.amount)),
            "return_url": f"{settings.SITE_URL}/payments/success/",
            "cancel_url": f"{settings.SITE_URL}/payments/cancel/",
            "notif_url": f"{settings.SITE_URL}/api/payments/callbacks/orange-money/",
            "lang": "fr",
            "reference": payment.reference
        }

        try:
            response = requests.post(
                f"{self.base_url}/webpayment",
                json=payload,
                headers=headers,
                timeout=30
            )

            if response.status_code == 201:
                data = response.json()
                payment.raw_response = data
                payment.status = PaymentStatus.INITIATED
                payment.save()

                return {
                    "redirect_url": data.get("payment_url"),
                    "transaction_id": data.get("notif_token"),
                    "instructions": "Veuillez confirmer le paiement sur votre mobile Orange Money"
                }
            else:
                payment.status = PaymentStatus.FAILED
                payment.raw_response = {"error": response.text}
                payment.save()
                raise Exception(f"Orange Money API error: {response.status_code}")

        except Exception as e:
            payment.status = PaymentStatus.FAILED
            payment.raw_response = {"error": str(e)}
            payment.save()
            raise

    def verify_payment(self, payment):
        """
        Vérifie le statut d'un paiement
        """
        headers = {
            "Authorization": f"Bearer {self._get_access_token()}",
            "Content-Type": "application/json"
        }

        try:
            response = requests.get(
                f"{self.base_url}/transaction/{payment.reference}",
                headers=headers,
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                return self._handle_verification_response(payment, data)
            else:
                return {"status": "pending", "message": "Vérification échouée"}

        except Exception as e:
            return {"status": "error", "message": str(e)}

    def _get_access_token(self):
        """
        Obtient le token d'accès Orange Money
        """
        # Implémentation simplifiée - à adapter selon la documentation Orange Money
        auth_url = "https://api.orange.com/oauth/v2/token"

        auth_data = {
            "grant_type": "client_credentials"
        }

        auth_response = requests.post(
            auth_url,
            data=auth_data,
            auth=(self.merchant_code, self.api_key),
            timeout=30
        )

        if auth_response.status_code == 200:
            return auth_response.json().get("access_token")
        else:
            raise Exception("Échec de l'authentification Orange Money")

    def _handle_verification_response(self, payment, data):
        """
        Traite la réponse de vérification
        """
        status = data.get("status")

        if status == "SUCCESS":
            payment.status = PaymentStatus.SUCCESS
            payment.external_reference = data.get("transaction_id")
            payment.save()

            # Mettre à jour la commande
            payment.order.status = 'confirmed'
            payment.order.payment_data = data
            payment.order.save()

            return {"status": "success", "message": "Paiement confirmé"}

        elif status in ["FAILED", "CANCELLED"]:
            payment.status = PaymentStatus.FAILED
            payment.save()
            return {"status": "failed", "message": "Paiement échoué"}

        else:
            return {"status": "pending", "message": "Paiement en attente"}