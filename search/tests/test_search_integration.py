from django.test import TestCase
from catalog.models import Product, Category
from search.documents import ProductDocument
from search.services.search_service import AdvancedSearchService
from django_elasticsearch_dsl.registries import registry


class SearchIntegrationTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Sacs", slug="sacs")
        self.product1 = Product.objects.create(
            name="Sac africain en pagne",
            slug="sac-africain-pagne",
            description="Magnifique sac artisanal en pagne africain",
            price=25000,
            stock=5,
            category=self.category,
            is_active=True
        )
        self.product2 = Product.objects.create(
            name="Bijou ethnique",
            slug="bijou-ethnique",
            description="Bijou traditionnel africain",
            price=15000,
            stock=3,
            category=self.category,
            is_active=True
        )

        # Indexer les produits
        registry.update(self.product1)
        registry.update(self.product2)

    def test_basic_search(self):
        results = AdvancedSearchService.search_products(query="africain")
        self.assertEqual(results['total'], 1)
        self.assertEqual(results['products'][0]['name'], "Sac africain en pagne")

    def test_advanced_search_filters(self):
        results = AdvancedSearchService.search_products(
            category_slug="sacs",
            min_price=20000,
            max_price=30000
        )
        self.assertEqual(results['total'], 1)
        self.assertEqual(results['products'][0]['name'], "Sac africain en pagne")

    def test_autocomplete(self):
        suggestions = AdvancedSearchService.autocomplete_suggestions("afric")
        self.assertIn("Sac africain en pagne", suggestions)