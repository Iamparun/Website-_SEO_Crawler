from rest_framework import generics
from .models import Domain, Page, Insight
from .serializers import DomainSerializer, PageSerializer, InsightSerializer

# ✅ Domains: GET + POST
class DomainListCreateView(generics.ListCreateAPIView):
    queryset = Domain.objects.all()
    serializer_class = DomainSerializer

# ✅ Pages: GET + POST
class PageListCreateView(generics.ListCreateAPIView):
    serializer_class = PageSerializer

    def get_queryset(self):
        domain_id = self.kwargs["domain_id"]
        return Page.objects.filter(domain_id=domain_id)

# ✅ Insights: GET (by page_id)
class InsightDetailView(generics.RetrieveAPIView):
    queryset = Insight.objects.all()
    serializer_class = InsightSerializer
    lookup_field = "page_id"

# ✅ Insights: POST (manual creation)
class InsightCreateView(generics.CreateAPIView):
    queryset = Insight.objects.all()
    serializer_class = InsightSerializer
