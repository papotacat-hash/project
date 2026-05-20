from django.db import models
from django.conf import settings

class ChatbotLog(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    mensaje_usuario = models.TextField()
    respuesta = models.TextField(blank=True)
    contexto = models.JSONField(null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Chat {self.id} - {self.usuario or 'anónimo'}"
