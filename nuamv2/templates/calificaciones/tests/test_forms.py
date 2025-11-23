from django.test import TestCase
from calificaciones.forms import CalificacionForm, CargaMasivaForm
from decimal import Decimal
from django.core.files.uploadedfile import SimpleUploadedFile

class CalificacionFormTest(TestCase):
    
    def test_form_valido(self):
        """Test: Formulario con datos válidos"""
        data = {
            'ejercicio': 2025,
            'secuencia': 1,
            'rut_empresa': '12345678-9',
            'razon_social': 'Test SA',
            'monto': '1000000.00',
            'factor_8': '0.5000',
        }
        form = CalificacionForm(data=data)
        self.assertTrue(form.is_valid())
    
    def test_suma_factores_invalida(self):
        """Test: Formulario inválido si suma factores > 1.0"""
        data = {
            'ejercicio': 2025,
            'secuencia': 1,
            'rut_empresa': '12345678-9',
            'razon_social': 'Test SA',
            'factor_8': '0.6000',
            'factor_9': '0.5000',  # Suma = 1.1
        }
        form = CalificacionForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('__all__', form.errors)
    
    def test_factores_opcionales(self):
        """Test: Factores son opcionales"""
        data = {
            'ejercicio': 2025,
            'secuencia': 1,
            'rut_empresa': '12345678-9',
            'razon_social': 'Test SA',
        }
        form = CalificacionForm(data=data)
        self.assertTrue(form.is_valid())
    
    def test_rut_formato_invalido(self):
        """Test: RUT con formato inválido"""
        data = {
            'ejercicio': 2025,
            'secuencia': 1,
            'rut_empresa': '12345678',  # Sin guión
            'razon_social': 'Test SA',
        }
        form = CalificacionForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('rut_empresa', form.errors)
    
    def test_monto_negativo(self):
        """Test: Monto negativo no permitido"""
        data = {
            'ejercicio': 2025,
            'secuencia': 1,
            'rut_empresa': '12345678-9',
            'razon_social': 'Test SA',
            'monto': '-1000.00',
        }
        form = CalificacionForm(data=data)
        self.assertFalse(form.is_valid())


class CargaMasivaFormTest(TestCase):
    
    def test_archivo_csv_valido(self):
        """Test: Archivo CSV válido"""
        csv_content = b"ejercicio,secuencia,rut_empresa,razon_social\n2025,1,12345678-9,Test SA"
        archivo = SimpleUploadedFile("test.csv", csv_content, content_type="text/csv")
        
        form = CargaMasivaForm(files={'archivo': archivo})
        self.assertTrue(form.is_valid())
    
    def test_extension_invalida(self):
        """Test: Extensión de archivo no soportada"""
        txt_content = b"contenido de texto"
        archivo = SimpleUploadedFile("test.txt", txt_content, content_type="text/plain")
        
        form = CargaMasivaForm(files={'archivo': archivo})
        self.assertFalse(form.is_valid())
        self.assertIn('archivo', form.errors)
