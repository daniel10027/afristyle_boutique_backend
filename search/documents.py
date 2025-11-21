from django_elasticsearch_dsl import Document, fields
from django_elasticsearch_dsl.registries import registry
from catalog.models import Product


@registry.register_document
class ProductDocument(Document):
    category_name = fields.KeywordField()
    category_slug = fields.KeywordField()
    image_urls = fields.TextField()
    current_price = fields.FloatField()

    class Index:
        name = 'products'
        settings = {
            'number_of_shards': 1,
            'number_of_replicas': 0
        }

    class Django:
        model = Product
        fields = [
            'id',
            'name',
            'slug',
            'description',
            'price',
            'stock',
            'is_active',
            'is_featured',
            'is_on_sale',
            'created_at',
        ]

    def get_queryset(self):
        return super().get_queryset().select_related('category').prefetch_related('images')

    def prepare_category_name(self, instance):
        return instance.category.name if instance.category else ""

    def prepare_category_slug(self, instance):
        return instance.category.slug if instance.category else ""

    def prepare_image_urls(self, instance):
        urls = []
        for image in instance.images.all():
            if image.image:
                try:
                    urls.append(image.image.url)
                except ValueError:
                    pass
        return urls

    def prepare_current_price(self, instance):
        return float(instance.current_price)