from django.urls import path
from search.api.views import (
    ProductSearchView,
    AdvancedSearchView,
    autocomplete_view,
    similar_products_view
)

urlpatterns = [
    path("products/", ProductSearchView.as_view(), name="search-products"),
    path("products/advanced/", AdvancedSearchView.as_view(), name="search-advanced"),
    path("autocomplete/", autocomplete_view, name="search-autocomplete"),
    path("similar/<int:product_id>/", similar_products_view, name="search-similar"),
]