from django.db import models
from django.conf import settings
from django.utils import timezone


class Expediente(models.Model):
    codigo = models.CharField(max_length=50, unique=True, blank=True)
    titulo = models.CharField(max_length=255)
    descripcion = models.TextField(blank=True)
    estado_choices = [
        ('recibido', 'Recibido'),
        ('evaluacion', 'En evaluación'),
        ('observado', 'Observado'),
        ('aprobado', 'Aprobado'),
        ('archivado', 'Archivado'),
    ]
    estado = models.CharField(max_length=20, choices=estado_choices, default='recibido')
    responsable = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.codigo:
            ts = timezone.now().strftime('%Y%m%d%H%M%S')
            self.codigo = f"EXP-{ts}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.codigo} - {self.titulo}"

    class Meta:
        indexes = [
            models.Index(fields=['fecha_creacion']),
            # GinIndex for full-text search on titulo and descripcion (Postgres)
        ]


class Documento(models.Model):
    expediente = models.ForeignKey(Expediente, related_name='documentos', on_delete=models.CASCADE)
    archivo = models.FileField(upload_to='documentos/')
    tipo = models.CharField(max_length=100, blank=True)
    descripcion = models.TextField(blank=True)
    pages_text = models.TextField(blank=True)  # OCR extracted text
    clasificacion = models.CharField(max_length=150, blank=True)
    fecha_subida = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Documento {self.id} ({self.tipo})"

    class Meta:
        indexes = [
            models.Index(fields=['fecha_subida']),
        ]


class Movimiento(models.Model):
    expediente = models.ForeignKey(Expediente, related_name='movimientos', on_delete=models.CASCADE)
    origen = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='movimientos_origen', on_delete=models.SET_NULL, null=True)
    destino = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='movimientos_destino', on_delete=models.SET_NULL, null=True)
    comentario = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)


class Observacion(models.Model):
    expediente = models.ForeignKey(Expediente, related_name='observaciones', on_delete=models.CASCADE)
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    texto = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Observación'
        verbose_name_plural = 'Observaciones'
