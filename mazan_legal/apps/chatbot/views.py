from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from django.conf import settings
from .models import ChatbotLog
import openai

openai.api_key = settings.OPENAI_API_KEY

class ChatAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        text = request.data.get('text')
        if not text:
            return Response({'error': 'No text provided'}, status=status.HTTP_400_BAD_REQUEST)

        # Guardar log inicial
        log = ChatbotLog.objects.create(usuario=request.user if request.user.is_authenticated else None, mensaje_usuario=text)

        # Llamada simple a OpenAI (placeholder) - configurar en entorno
        if settings.OPENAI_API_KEY:
            try:
                resp = openai.Completion.create(
                    engine='text-davinci-003',
                    prompt=f"Eres un asistente legal municipal. Responde brevemente: {text}",
                    max_tokens=300,
                )
                answer = resp.choices[0].text.strip()
            except Exception as e:
                answer = f"Error en la API de IA: {str(e)}"
        else:
            answer = "Chatbot no configurado. Contacte al administrador."

        log.respuesta = answer
        log.save()

        return Response({'answer': answer})
