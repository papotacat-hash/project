from rest_framework import viewsets, permissions, filters
from .models import Expediente, Documento
from .serializers import ExpedienteSerializer, DocumentoSerializer
from rest_framework.parsers import MultiPartParser, FormParser
from .tasks import ocr_and_classify_document
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank
from .filters import ExpedienteFilter
from django_filters.rest_framework import DjangoFilterBackend


class ExpedienteViewSet(viewsets.ModelViewSet):
    queryset = Expediente.objects.all().order_by('-fecha_creacion')
    serializer_class = ExpedienteSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = ExpedienteFilter
    ordering_fields = ['fecha_creacion', 'fecha_actualizacion']

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.query_params.get('q')
        if q:
            vector = (
                SearchVector('titulo', weight='A') +
                SearchVector('descripcion', weight='B') +
                SearchVector('documentos__pages_text', weight='C')
            )
            query = SearchQuery(q)
            qs = qs.annotate(rank=SearchRank(vector, query)).filter(rank__gte=0.1).order_by('-rank', '-fecha_creacion').distinct()
        return qs


class DocumentoViewSet(viewsets.ModelViewSet):
    queryset = Documento.objects.all().order_by('-fecha_subida')
    serializer_class = DocumentoSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)

    def perform_create(self, serializer):
        instance = serializer.save()
        try:
            # Encolar tarea asíncrona para OCR y clasificación
            ocr_and_classify_document.delay(instance.id)
        except Exception:
            # No bloquear la creación si la cola no está disponible
            pass
        return instance
