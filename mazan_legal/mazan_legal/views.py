from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from apps.expedientes.models import Expediente, Movimiento
from apps.chatbot.models import ChatbotLog

User = get_user_model()


def home(request):
    return render(request, 'public_home.html')


def login_page(request):
    return render(request, 'login.html')


@login_required
def dashboard(request):
    user = request.user
    role = getattr(user, 'role', None)
    is_admin = role and role.name.lower() == 'administrador'
    is_legal = role and role.name.lower() == 'asesor legal'

    total_expedientes = Expediente.objects.count()
    pendientes_count = Expediente.objects.filter(estado__in=['evaluacion', 'observado']).count()
    alertas_count = Expediente.objects.filter(estado='observado').count()
    consultas_count = ChatbotLog.objects.count()
    recent_movements = Movimiento.objects.select_related('expediente', 'origen', 'destino').order_by('-fecha')[:4]

    return render(request, 'dashboard.html', {
        'is_admin': is_admin,
        'is_legal': is_legal,
        'role_name': role.name if role else 'Usuario',
        'total_expedientes': total_expedientes,
        'pendientes_count': pendientes_count,
        'alertas_count': alertas_count,
        'consultas_count': consultas_count,
        'recent_movements': recent_movements,
    })


@login_required
def expedientes_page(request):
    return render(request, 'expedientes.html')


@login_required
def chatbot_page(request):
    return render(request, 'chatbot.html')


@login_required
def usuarios_page(request):
    return render(request, 'usuarios.html')
