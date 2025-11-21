from __future__ import annotations

from django.urls import path

from cms.api.views import PageListView, PageDetailView, HomepageView

urlpatterns = [
    path("pages/", PageListView.as_view(), name="cms-pages-list"),
    path("pages/<slug:slug>/", PageDetailView.as_view(), name="cms-pages-detail"),
    path("homepage/", HomepageView.as_view(), name="cms-homepage"),
]
