from rest_framework import serializers
from .models import Expediente, Documento, Movimiento, Observacion

class DocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Documento
        fields = '__all__'

class MovimientoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movimiento
        fields = '__all__'

class ObservacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Observacion
        fields = '__all__'

class ExpedienteSerializer(serializers.ModelSerializer):
    documentos = DocumentoSerializer(many=True, read_only=True)
    movimientos = MovimientoSerializer(many=True, read_only=True)
    observaciones = ObservacionSerializer(many=True, read_only=True)

    class Meta:
        model = Expediente
        fields = '__all__'
