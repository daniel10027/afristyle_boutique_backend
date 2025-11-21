import logging
from django.http import JsonResponse
from rest_framework.views import exception_handler
from rest_framework import status

logger = logging.getLogger('afristyle')


class ExceptionHandlingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_exception(self, request, exception):
        logger.error(
            f"Exception occurred: {str(exception)}",
            exc_info=True,
            extra={'request': request}
        )

        # Vous pouvez personnaliser la réponse d'erreur ici
        return None


def custom_exception_handler(exc, context):
    # Appeler le handler DRF par défaut
    response = exception_handler(exc, context)

    if response is None:
        logger.error(
            f"Unhandled exception: {str(exc)}",
            exc_info=True,
            extra={'context': context}
        )

        # Réponse d'erreur générique pour les exceptions non gérées
        response = JsonResponse({
            'error': 'Une erreur interne est survenue',
            'detail': str(exc) if str(exc) else 'Erreur inconnue'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return response