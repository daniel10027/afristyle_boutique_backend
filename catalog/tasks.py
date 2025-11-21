from __future__ import annotations

from celery import shared_task


@shared_task
def reindex_product_in_search(product_id: int) -> None:
    """
    Tâche asynchrone pour réindexer un produit dans le moteur de recherche.

    L'implémentation concrète sera faite quand on branchera Elasticsearch
    dans l'app 'search'.
    """
    # TODO: appeler search.services.indexing.reindex_product(product_id)
    return None
