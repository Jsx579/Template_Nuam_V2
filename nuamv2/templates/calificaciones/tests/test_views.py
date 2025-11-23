from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User, Group
from calificaciones.models import Calificacion
from decimal import Decimal

class CalificacionViewsTest(TestCase):
    
    def setUp(self):
        """Configuración inicial"""
        self.client = Client()
        
        # Crear grupos
        self.admin_group = Group.objects.create(name='Administrador')
        self.corredor_group = Group.objects.create(name='Corredor')
        self.auditor_group = Group.objects.create(name='Auditor')
        
        # Crear usuarios
        self.admin = User.objects.create_user(
            username='admin',
            password='admin123'
        )
        self.admin.groups.add(self.admin_group)
        
        self.corredor = User.objects.create_user(
            username='corredor',
            password='corredor123'
        )
        self.corredor.groups.add(self.corredor_group)
        
        self.auditor = User.objects.create_user(
            username='auditor',
            password='auditor123'
        )
        self.auditor.groups.add(self.auditor_group)
        
        # Crear calificación de prueba
        self.calificacion = Calificacion.objects.create(
            ejercicio=2025,
            secuencia=1,
            rut_empresa='12345678-9',
            razon_social='Test SpA',
            monto=Decimal('1000000.00'),
            creado_por=self.admin
        )
    
    def test_listar_requiere_login(self):
        """Test: Listar requiere autenticación"""
        response = self.client.get(reverse('calificaciones:listar'))
        self.assertEqual(response.status_code, 302)  # Redirect a login
    
    def test_listar_autenticado(self):
        """Test: Usuario autenticado puede listar"""
        self.client.login(username='admin', password='admin123')
        response = self.client.get(reverse('calificaciones:listar'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test SpA')
    
    def test_crear_solo_admin_corredor(self):
        """Test: Solo admin y corredor pueden crear"""
        # Auditor no puede crear
        self.client.login(username='auditor', password='auditor123')
        response = self.client.get(reverse('calificaciones:crear'))
        self.assertEqual(response.status_code, 302)  # Redirect sin permisos
        
        # Admin puede crear
        self.client.login(username='admin', password='admin123')
        response = self.client.get(reverse('calificaciones:crear'))
        self.assertEqual(response.status_code, 200)
    
    def test_crear_calificacion_post(self):
        """Test: POST crear calificación válida"""
        self.client.login(username='corredor', password='corredor123')
        
        data = {
            'ejercicio': 2025,
            'secuencia': 100,
            'rut_empresa': '11111111-1',
            'razon_social': 'Nueva Empresa SA',
            'monto': '500000.00',
            'factor_8': '0.2000',
            'factor_9': '0.3000',
        }
        
        response = self.client.post(reverse('calificaciones:crear'), data)
        self.assertEqual(response.status_code, 302)  # Redirect después de crear
        
        # Verificar que se creó
        self.assertTrue(
            Calificacion.objects.filter(rut_empresa='11111111-1').exists()
        )
    
    def test_editar_calificacion(self):
        """Test: Editar calificación existente"""
        self.client.login(username='admin', password='admin123')
        
        data = {
            'ejercicio': 2025,
            'secuencia': 1,
            'rut_empresa': '12345678-9',
            'razon_social': 'Test SpA MODIFICADA',
            'monto': '2000000.00',
        }
        
        response = self.client.post(
            reverse('calificaciones:editar', args=[self.calificacion.pk]),
            data
        )
        
        self.calificacion.refresh_from_db()
        self.assertEqual(self.calificacion.razon_social, 'Test SpA MODIFICADA')
        self.assertEqual(self.calificacion.monto, Decimal('2000000.00'))
    
    def test_eliminar_calificacion(self):
        """Test: Eliminar calificación"""
        self.client.login(username='admin', password='admin123')
        
        pk = self.calificacion.pk
        response = self.client.post(
            reverse('calificaciones:eliminar', args=[pk])
        )
        
        self.assertFalse(Calificacion.objects.filter(pk=pk).exists())
    
    def test_auditor_solo_lectura(self):
        """Test: Auditor solo puede ver, no editar/eliminar"""
        self.client.login(username='auditor', password='auditor123')
        
        # Puede ver detalle
        response = self.client.get(
            reverse('calificaciones:detalle', args=[self.calificacion.pk])
        )
        self.assertEqual(response.status_code, 200)
        
        # No puede editar
        response = self.client.get(
            reverse('calificaciones:editar', args=[self.calificacion.pk])
        )
        self.assertEqual(response.status_code, 302)  # Redirect sin permisos
