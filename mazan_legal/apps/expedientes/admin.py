from django.contrib import admin
from .models import Expediente, Documento, Movimiento, Observacion

@admin.register(Expediente)
class ExpedienteAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'titulo', 'estado', 'responsable', 'fecha_creacion')
    search_fields = ('codigo', 'titulo')

@admin.register(Documento)
class DocumentoAdmin(admin.ModelAdmin):
    list_display = ('id', 'expediente', 'tipo', 'clasificacion', 'fecha_subida')

@admin.register(Movimiento)
class MovimientoAdmin(admin.ModelAdmin):
    list_display = ('expediente', 'origen', 'destino', 'fecha')

@admin.register(Observacion)
class ObservacionAdmin(admin.ModelAdmin):
    list_display = ('expediente', 'autor', 'fecha')
