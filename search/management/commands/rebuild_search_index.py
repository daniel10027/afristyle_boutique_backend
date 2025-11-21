from django.core.management.base import BaseCommand
from django_elasticsearch_dsl.registries import registry


class Command(BaseCommand):
    help = 'Rebuild Elasticsearch index'

    def add_arguments(self, parser):
        parser.add_argument(
            '--models',
            nargs='+',
            help='Specific models to reindex'
        )

    def handle(self, *args, **options):
        models = options.get('models')

        if models:
            for model in models:
                self.stdout.write(f'Rebuilding index for {model}')
                registry.update_document(model)
        else:
            self.stdout.write('Rebuilding all indexes...')
            registry.update_all_documents()

        self.stdout.write(
            self.style.SUCCESS('Successfully rebuilt search index')
        )