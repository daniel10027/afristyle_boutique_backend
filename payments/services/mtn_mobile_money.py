import requests
from django.conf import settings

class MTNMobileMoneyService:
    def __init__(self):
        self.api_key = settings.MTN_MOBILE_MONEY_API_KEY
        self.subscription_key = settings.MTN_SUBSCRIPTION_KEY
        self.base_url = getattr(settings, 'MTN_BASE_URL',
                                'https://sandbox.momodeveloper.mtn.com')

    def initiate_payment(self, amount, reference, customer_phone):
        """
        Initie un paiement MTN Mobile Money
        """
        headers = {
            "Authorization": f"Bearer {self._get_access_token()}",
            "X-Target-Environment": "sandbox",
            "Content-Type": "application/json",
            "Ocp-Apim-Subscription-Key": self.subscription_key,
            "X-Reference-Id": reference
        }

        payload = {
            "amount": str(amount),
            "currency": "XOF",
            "externalId": reference,
            "payer": {
                "partyIdType": "MSISDN",
                "partyId": self._format_phone_number(customer_phone)
            },
            "payerMessage": "Paiement AfriStyle Boutique",
            "payeeNote": f"Commande {reference}"
        }

        try:
            response = requests.post(
                f"{self.base_url}/collection/v1_0/requesttopay",
                json=payload,
                headers=headers,
                timeout=30
            )

            if response.status_code in [200, 202]:
                # Vérifier le statut de la transaction
                return self._check_transaction_status(reference)
            else:
                raise Exception(f"MTN API error: {response.status_code} - {response.text}")

        except Exception as e:
            raise Exception(f"Erreur MTN Mobile Money: {str(e)}")

    def _get_access_token(self):
        """
        Obtient le token d'accès MTN
        """
        auth_url = f"{self.base_url}/collection/token/"
        headers = {
            "Authorization": f"Basic {self.api_key}",
            "Ocp-Apim-Subscription-Key": self.subscription_key
        }

        try:
            response = requests.post(auth_url, headers=headers, timeout=30)
            if response.status_code == 200:
                return response.json().get("access_token")
            else:
                raise Exception("Échec de l'authentification MTN")
        except Exception as e:
            raise Exception(f"Erreur d'authentification MTN: {str(e)}")

    def _check_transaction_status(self, reference):
        """
        Vérifie le statut d'une transaction MTN
        """
        headers = {
            "Authorization": f"Bearer {self._get_access_token()}",
            "X-Target-Environment": "sandbox",
            "Ocp-Apim-Subscription-Key": self.subscription_key
        }

        try:
            response = requests.get(
                f"{self.base_url}/collection/v1_0/requesttopay/{reference}",
                headers=headers,
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                status = data.get("status")

                if status == "SUCCESSFUL":
                    return {
                        "status": "success",
                        "transaction_id": data.get("financialTransactionId"),
                        "message": "Paiement réussi"
                    }
                elif status in ["FAILED", "EXPIRED"]:
                    return {
                        "status": "failed",
                        "message": "Paiement échoué"
                    }
                else:
                    return {
                        "status": "pending",
                        "message": "En attente de confirmation"
                    }
            else:
                return {
                    "status": "pending",
                    "message": "En attente de vérification"
                }

        except Exception as e:
            return {
                "status": "error",
                "message": f"Erreur de vérification: {str(e)}"
            }

    def _format_phone_number(self, phone):
        """
        Formate le numéro de téléphone pour MTN
        """
        # Supprimer les espaces et le +
        cleaned = phone.replace(' ', '').replace('+', '')

        # S'assurer que c'est un numéro MTN Côte d'Ivoire
        if cleaned.startswith('225'):
            return cleaned
        elif cleaned.startswith('05') or cleaned.startswith('07'):
            return '225' + cleaned[1:]
        else:
            return '225' + cleaned