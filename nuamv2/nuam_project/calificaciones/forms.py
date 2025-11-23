from django import forms
from django.core.exceptions import ValidationError
from .models import Calificacion
from decimal import Decimal
import re

class CalificacionForm(forms.ModelForm):
    """Formulario para carga manual - Factores opcionales"""
    
    class Meta:
        model = Calificacion
        fields = [
            'ejercicio', 'secuencia', 'rut_empresa', 'razon_social', 'monto',
            'factor_8', 'factor_9', 'factor_10', 'factor_11', 'factor_12',
            'factor_13', 'factor_14', 'factor_15', 'factor_16', 'factor_17',
            'factor_18', 'factor_19'
        ]
        widgets = {
            'ejercicio': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '2025',
                'min': '2000',
                'max': '2100'
            }),
            'secuencia': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '1',
                'min': '1'
            }),
            'rut_empresa': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '12345678-9',
                'pattern': '[0-9]{7,8}-[0-9Kk]'
            }),
            'razon_social': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de la empresa'
            }),
            'monto': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '1000000.00',
                'step': '0.01',
                'min': '0'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Hacer todos los factores opcionales
        factor_fields = [f'factor_{i}' for i in range(8, 20)]
        for field_name in factor_fields:
            self.fields[field_name].required = False
            self.fields[field_name].widget.attrs.update({
                'class': 'form-control',
                'placeholder': '0.0000',
                'step': '0.0001',
                'min': '0',
                'max': '1'
            })
        
        # Monto es opcional
        self.fields['monto'].required = False
    
    def clean_rut_empresa(self):
        """Validar y sanitizar RUT"""
        rut = self.cleaned_data.get('rut_empresa', '').strip()
        
        # Eliminar puntos y espacios
        rut = rut.replace('.', '').replace(' ', '').upper()
        
        # Validar formato básico
        if not re.match(r'^\d{7,8}-[0-9Kk]$', rut):
            raise ValidationError('Formato de RUT inválido. Use: 12345678-9')
        
        return rut
    
    def clean_ejercicio(self):
        """Validar que sea un año válido"""
        ejercicio = self.cleaned_data.get('ejercicio')
        
        if ejercicio and (ejercicio < 2000 or ejercicio > 2100):
            raise ValidationError('El ejercicio debe estar entre 2000 y 2100')
        
        return ejercicio
    
    def clean_secuencia(self):
        """Validar que sea positivo"""
        secuencia = self.cleaned_data.get('secuencia')
        
        if secuencia and secuencia < 1:
            raise ValidationError('La secuencia debe ser mayor a 0')
        
        return secuencia
    
    def clean_monto(self):
        """Validar y sanitizar monto"""
        monto = self.cleaned_data.get('monto')
        
        if monto is not None and monto < 0:
            raise ValidationError('El monto no puede ser negativo')
        
        return monto
    
    def clean(self):
        """Validación global: suma de factores <= 1.0"""
        cleaned_data = super().clean()
        
        # Obtener todos los factores
        factores = []
        for i in range(8, 20):
            factor_value = cleaned_data.get(f'factor_{i}')
            if factor_value is not None:
                # Sanitizar: convertir a Decimal
                try:
                    factor_decimal = Decimal(str(factor_value))
                    if factor_decimal < 0 or factor_decimal > 1:
                        self.add_error(f'factor_{i}', f'El factor {i} debe estar entre 0 y 1')
                    factores.append(factor_decimal)
                except:
                    self.add_error(f'factor_{i}', f'El factor {i} debe ser un número válido')
        
        # Validar suma
        if factores:
            suma = sum(factores)
            if suma > Decimal('1.0'):
                raise ValidationError(
                    f'La suma de todos los factores ({suma}) no puede exceder 1.0'
                )
        
        return cleaned_data


class CargaMasivaForm(forms.Form):
    """Formulario para carga masiva desde CSV/Excel"""
    
    archivo = forms.FileField(
        label='Archivo CSV o Excel',
        help_text='Formatos soportados: .csv, .xlsx, .xls',
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.csv,.xlsx,.xls'
        })
    )
    
    def clean_archivo(self):
        archivo = self.cleaned_data.get('archivo')
        
        if not archivo:
            raise ValidationError('Debe seleccionar un archivo')
        
        # Validar extensión
        nombre = archivo.name.lower()
        extensiones_validas = ['.csv', '.xlsx', '.xls']
        
        if not any(nombre.endswith(ext) for ext in extensiones_validas):
            raise ValidationError(
                f'Formato no soportado. Use: {", ".join(extensiones_validas)}'
            )
        
        # Validar tamaño (máximo 5MB)
        if archivo.size > 5 * 1024 * 1024:
            raise ValidationError('El archivo no puede superar 5MB')
        
        return archivo
