from django_elasticsearch_dsl.registries import registry
from catalog.models import Product


class IndexingService:
    @staticmethod
    def index_all_products():
        """Indexe tous les produits dans Elasticsearch"""
        print("Indexation de tous les produits...")

        # Réinitialiser l'index
        registry.delete_aliases()

        # Créer l'index
        for index in registry.get_indices():
            index.delete(ignore=404)
            index.create()

        # Indexer tous les produits actifs
        products = Product.objects.filter(is_active=True)
        count = 0

        for product in products:
            registry.update(product)
            count += 1

        print(f"✅ {count} produits indexés avec succès")
        return count

    @staticmethod
    def get_index_stats():
        """Retourne les statistiques de l'index"""
        try:
            from elasticsearch import Elasticsearch
            es = Elasticsearch(['http://elasticsearch:9200'])
            stats = es.indices.stats(index='products')
            return stats
        except Exception as e:
            print(f"Erreur lors de la récupération des stats: {e}")
            return None