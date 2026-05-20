from django.test import TestCase
from .models import Role, User


class UsuariosModelTest(TestCase):
    def test_role_and_user_creation(self):
        role = Role.objects.create(name='Asesor', description='Rol de prueba')
        user = User.objects.create_user(username='usuario1', password='secret')
        user.role = role
        user.save()
        self.assertEqual(user.role.name, 'Asesor')
