# Prototipo/validators.py
"""
Validadores para Calificaciones Tributarias según Product Backlog
HUN-104: Validar suma de factores <= 1
"""
from decimal import Decimal, InvalidOperation
from django.core.exceptions import ValidationError


class CalificacionValidator:
    """Validador para calificaciones y factores"""
    
    # Factores que deben sumar <= 1 (F8 a F16)
    FACTORES_SUMA = [
        'factor_8', 'factor_9', 'factor_10', 'factor_11',
        'factor_12', 'factor_13', 'factor_14', 'factor_15', 'factor_16'
    ]
    
    @staticmethod
    def validar_suma_factores(factor_instance):
        """
        Validación crítica: Suma de factores 8-16 debe ser <= 1
        Según Tipos-de-Datos-Nuam.xlsx
        """
        suma = Decimal('0')
        factores_dict = {}
        
        # Obtener valores de los factores
        for campo in CalificacionValidator.FACTORES_SUMA:
            valor = getattr(factor_instance, campo, Decimal('0'))
            if valor is None:
                valor = Decimal('0')
            factores_dict[campo] = valor
            suma += valor
        
        if suma > Decimal('1'):
            raise ValidationError(
                f'La suma de factores 8-16 ({suma}) excede el límite de 1. '
                f'Factores: {factores_dict}'
            )
        
        return True
    
    @staticmethod
    def validar_factor_individual(valor, campo_nombre):
        """Validar que un factor individual sea válido"""
        if valor is None:
            return Decimal('0')
        
        try:
            valor_decimal = Decimal(str(valor))
        except (InvalidOperation, ValueError, TypeError):
            raise ValidationError(
                f'{campo_nombre}: Valor inválido "{valor}". Debe ser un número decimal.'
            )
        
        # Validar rango
        if valor_decimal < 0:
            raise ValidationError(
                f'{campo_nombre}: No puede ser negativo. Valor: {valor_decimal}'
            )
        
        if valor_decimal > 1:
            raise ValidationError(
                f'{campo_nombre}: No puede ser mayor que 1. Valor: {valor_decimal}'
            )
        
        # Validar precisión (8 decimales máximo)
        if valor_decimal.as_tuple().exponent < -8:
            raise ValidationError(
                f'{campo_nombre}: Máximo 8 decimales permitidos. Valor: {valor_decimal}'
            )
        
        return valor_decimal
    
    @staticmethod
    def validar_calificacion_completa(calificacion, factores):
        """Validar una calificación completa con todos sus factores"""
        errores = []
        
        # Validar campos obligatorios de Calificación
        if not calificacion.mercado:
            errores.append("Mercado es obligatorio")
        
        if not calificacion.instrumento:
            errores.append("Instrumento es obligatorio")
        
        if not calificacion.ejercicio:
            errores.append("Ejercicio es obligatorio")
        
        # Validar factores
        try:
            CalificacionValidator.validar_suma_factores(factores)
        except ValidationError as e:
            errores.append(str(e))
        
        if errores:
            raise ValidationError(errores)
        
        return True


def validar_archivo_csv(file):
    """Validar archivo CSV antes de procesarlo"""
    # Validar extensión
    if not file.name.endswith('.csv'):
        raise ValidationError('El archivo debe ser CSV')
    
    # Validar tamaño (máximo 10MB)
    if file.size > 10 * 1024 * 1024:
        raise ValidationError('El archivo excede el tamaño máximo de 10MB')
    
    return True
