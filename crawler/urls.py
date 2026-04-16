from django.urls import path
from .views import DomainListCreateView, PageListCreateView, InsightDetailView, InsightCreateView

urlpatterns = [
    path("domains/", DomainListCreateView.as_view(), name="domain-list-create"),
    path("domains/<int:domain_id>/pages/", PageListCreateView.as_view(), name="page-list-create"),
    path("pages/<int:page_id>/insights/", InsightDetailView.as_view(), name="insight-detail"),
    path("insights/", InsightCreateView.as_view(), name="insight-create"),
]
