from __future__ import annotations

from typing import Any

from rest_framework.exceptions import APIException
from rest_framework import status


class BusinessError(APIException):
    """
    Exception métier générique.

    Permet d'envoyer des messages clairs au front sans exposer de détails techniques.
    """

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Une erreur métier est survenue."
    default_code = "business_error"

    def __init__(self, detail: Any = None, status_code: int | None = None):
        if status_code is not None:
            self.status_code = status_code
        super().__init__(detail=detail or self.default_detail)


class NotFoundError(BusinessError):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "Ressource introuvable."
    default_code = "not_found"


class PermissionDeniedError(BusinessError):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Vous n'avez pas les permissions nécessaires pour cette action."
    default_code = "permission_denied"
