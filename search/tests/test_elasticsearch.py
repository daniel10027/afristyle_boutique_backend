from django.test import TestCase
from catalog.models import Product, Category
from search.documents import ProductDocument


class ElasticsearchTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Sacs", slug="sacs")
        self.product = Product.objects.create(
            name="Sac africain",
            slug="sac-africain",
            description="Magnifique sac artisanal",
            price=15000,
            stock=10,
            category=self.category,
            is_active=True
        )

    def test_product_indexing(self):
        # Vérifier que le produit est indexé
        doc = ProductDocument.get(id=self.product.id)
        self.assertEqual(doc.name, "Sac africain")
        self.assertEqual(doc.category_name, "Sacs")

    def test_search_functionality(self):
        # Tester la recherche
        s = ProductDocument.search().query("match", name="africain")
        response = s.execute()

        self.assertEqual(len(response), 1)
        self.assertEqual(response[0].name, "Sac africain")