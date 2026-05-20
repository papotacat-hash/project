from rest_framework import routers
from .views import ExpedienteViewSet, DocumentoViewSet

router = routers.DefaultRouter()
router.register(r'expedientes', ExpedienteViewSet)
router.register(r'documentos', DocumentoViewSet)

urlpatterns = router.urls
