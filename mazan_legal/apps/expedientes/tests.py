from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from .models import Expediente, Documento
from django.core.files.uploadedfile import SimpleUploadedFile


class ExpedienteModelTest(TestCase):
    def test_codigo_generado_automaticamente(self):
        exp = Expediente.objects.create(titulo='Prueba expediente')
        self.assertTrue(exp.codigo.startswith('EXP-'))


class ExpedienteAPITest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='tester', password='pass123')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_list_expedientes(self):
        Expediente.objects.create(titulo='Exp 1')
        resp = self.client.get('/api/expedientes/')
        self.assertEqual(resp.status_code, 200)
        self.assertIsInstance(resp.json(), list)

    def test_create_documento_and_fields(self):
        exp = Expediente.objects.create(titulo='Exp Doc')
        file_data = SimpleUploadedFile('test.txt', b'contenido de prueba', content_type='text/plain')
        resp = self.client.post('/api/documentos/', {'expediente': exp.id, 'archivo': file_data}, format='multipart')
        self.assertIn(resp.status_code, (200, 201))
        doc = Documento.objects.first()
        self.assertIsNotNone(doc)
