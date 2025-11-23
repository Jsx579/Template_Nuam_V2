from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from decimal import Decimal
from calificaciones.models import Calificacion

class CalificacionModelTest(TestCase):
    
    def setUp(self):
        """Configuración inicial para cada test"""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_crear_calificacion_valida(self):
        """Test: Crear calificación con datos válidos"""
        calificacion = Calificacion.objects.create(
            ejercicio=2025,
            secuencia=1,
            rut_empresa='12345678-9',
            razon_social='Empresa Test SpA',
            monto=Decimal('1000000.00'),
            factor_8=Decimal('0.5000'),
            creado_por=self.user
        )
        
        self.assertEqual(calificacion.ejercicio, 2025)
        self.assertEqual(calificacion.rut_empresa, '12345678-9')
        self.assertEqual(calificacion.monto, Decimal('1000000.00'))
    
    def test_suma_factores_excede_uno(self):
        """Test: Validación de suma de factores > 1.0"""
        calificacion = Calificacion(
            ejercicio=2025,
            secuencia=2,
            rut_empresa='87654321-K',
            razon_social='Test Ltda',
            factor_8=Decimal('0.6000'),
            factor_9=Decimal('0.5000'),  # Suma = 1.1
            creado_por=self.user
        )
        
        with self.assertRaises(ValidationError):
            calificacion.full_clean()
    
    def test_factores_opcionales(self):
        """Test: Factores pueden ser NULL"""
        calificacion = Calificacion.objects.create(
            ejercicio=2025,
            secuencia=3,
            rut_empresa='11111111-1',
            razon_social='Solo Requeridos SA',
            creado_por=self.user
        )
        
        self.assertIsNone(calificacion.factor_8)
        self.assertIsNone(calificacion.factor_9)
        self.assertIsNone(calificacion.monto)
    
    def test_ejercicio_fuera_rango(self):
        """Test: Ejercicio debe estar en rango válido"""
        calificacion = Calificacion(
            ejercicio=1999,  # Fuera de rango
            secuencia=1,
            rut_empresa='12345678-9',
            razon_social='Test',
            creado_por=self.user
        )
        
        with self.assertRaises(ValidationError):
            calificacion.full_clean()
    
    def test_monto_negativo(self):
        """Test: Monto no puede ser negativo"""
        calificacion = Calificacion(
            ejercicio=2025,
            secuencia=1,
            rut_empresa='12345678-9',
            razon_social='Test',
            monto=Decimal('-1000.00'),
            creado_por=self.user
        )
        
        with self.assertRaises(ValidationError):
            calificacion.full_clean()
    
    def test_unique_together(self):
        """Test: No puede haber duplicados ejercicio+secuencia+rut"""
        Calificacion.objects.create(
            ejercicio=2025,
            secuencia=1,
            rut_empresa='12345678-9',
            razon_social='Primera',
            creado_por=self.user
        )
        
        with self.assertRaises(Exception):
            Calificacion.objects.create(
                ejercicio=2025,
                secuencia=1,
                rut_empresa='12345678-9',
                razon_social='Duplicada',
                creado_por=self.user
            )
