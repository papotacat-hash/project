import django_filters
from .models import Expediente


class ExpedienteFilter(django_filters.FilterSet):
    fecha_creacion_after = django_filters.DateTimeFilter(field_name='fecha_creacion', lookup_expr='gte')
    fecha_creacion_before = django_filters.DateTimeFilter(field_name='fecha_creacion', lookup_expr='lte')
    fecha_actualizacion_after = django_filters.DateTimeFilter(field_name='fecha_actualizacion', lookup_expr='gte')
    fecha_actualizacion_before = django_filters.DateTimeFilter(field_name='fecha_actualizacion', lookup_expr='lte')

    class Meta:
        model = Expediente
        fields = ['estado', 'responsable', 'fecha_creacion_after', 'fecha_creacion_before', 'fecha_actualizacion_after', 'fecha_actualizacion_before']
