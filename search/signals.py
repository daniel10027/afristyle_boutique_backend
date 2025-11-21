from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django_elasticsearch_dsl.registries import registry


@receiver(post_save)
def update_document(sender, **kwargs):
    """Met à jour le document Elasticsearch après sauvegarde"""
    app_label = sender._meta.app_label
    model_name = sender._meta.model_name

    # Indexer les produits
    if app_label == 'catalog' and model_name == 'product':
        instance = kwargs['instance']
        registry.update(instance)


@receiver(post_delete)
def delete_document(sender, **kwargs):
    """Supprime le document Elasticsearch après suppression"""
    app_label = sender._meta.app_label
    model_name = sender._meta.model_name

    if app_label == 'catalog' and model_name == 'product':
        instance = kwargs['instance']
        registry.delete(instance)