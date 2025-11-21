from search.documents import ProductDocument


class AdvancedSearchService:
    @staticmethod
    def search_products(
            query: str = None,
            category_slug: str = None,
            min_price: float = None,
            max_price: float = None,
            in_stock: bool = True,
            featured: bool = None,
            on_sale: bool = None,
            sort_by: str = 'created_at',
            sort_order: str = 'desc',
            page: int = 1,
            page_size: int = 20
    ):
        # Construction de la recherche
        s = ProductDocument.search().filter('term', is_active=True)

        # Filtre par stock
        if in_stock:
            s = s.filter('range', stock={'gt': 0})

        # Filtre par catégorie
        if category_slug:
            s = s.filter('term', category_slug=category_slug)

        # Filtre par prix
        price_range = {}
        if min_price is not None:
            price_range['gte'] = min_price
        if max_price is not None:
            price_range['lte'] = max_price
        if price_range:
            s = s.filter('range', current_price=price_range)

        # Filtre featured/on_sale
        if featured is not None:
            s = s.filter('term', is_featured=featured)
        if on_sale is not None:
            s = s.filter('term', is_on_sale=on_sale)

        # Recherche texte
        if query:
            s = s.query(
                'multi_match',
                query=query,
                fields=[
                    'name^3',
                    'description^2',
                    'category_name'
                ],
                fuzziness='AUTO'
            )

        # Tri
        if sort_by in ['name', 'price', 'created_at']:
            sort_field = f"{sort_by}.keyword" if sort_by == 'name' else sort_by
            if sort_order == 'desc':
                sort_field = f"-{sort_field}"
            s = s.sort(sort_field)

        # Pagination
        start = (page - 1) * page_size
        s = s[start:start + page_size]

        # Exécution
        response = s.execute()

        return {
            'total': response.hits.total.value,
            'products': [hit.to_dict() for hit in response],
            'page': page,
            'page_size': page_size,
            'has_next': (start + page_size) < response.hits.total.value
        }

    @staticmethod
    def autocomplete_suggestions(query: str, limit: int = 10):
        """Suggestions de recherche en temps réel"""
        s = ProductDocument.search().filter('term', is_active=True)

        if query:
            s = s.query(
                'match_phrase_prefix',
                name=query
            )

        s = s[:limit]
        response = s.execute()

        return [hit.name for hit in response]

    @staticmethod
    def similar_products(product_id: int, limit: int = 8):
        """Produits similaires"""
        try:
            product = ProductDocument.get(id=product_id)

            s = ProductDocument.search().filter('term', is_active=True)
            s = s.filter('range', stock={'gt': 0})
            s = s.filter('bool', must_not=[{'term': {'_id': product_id}}])

            if product.category_slug:
                s = s.query(
                    'more_like_this',
                    fields=['name', 'description', 'category_name'],
                    like=[{'_id': product_id}],
                    min_term_freq=1,
                    max_query_terms=12
                )

            s = s[:limit]
            response = s.execute()

            return [hit.to_dict() for hit in response]
        except Exception:
            return []