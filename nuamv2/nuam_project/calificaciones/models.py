from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from decimal import Decimal

class Calificacion(models.Model):
    # Identificador único - Auto incremental por defecto de Django
    # Si quieres basado en secuencia, descomenta la siguiente línea:
    # identificador = models.CharField(max_length=20, unique=True, editable=False)
    
    # Campos obligatorios
    ejercicio = models.PositiveIntegerField(
        validators=[MinValueValidator(2000), MaxValueValidator(2100)],
        help_text="Año del ejercicio tributario (ej: 2025)"
    )
    secuencia = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Número de secuencia"
    )
    
    # Datos de la empresa
    rut_empresa = models.CharField(max_length=12, help_text="RUT sin puntos, con guión (ej: 12345678-9)")
    razon_social = models.CharField(max_length=255)
    
    # Monto - NUEVO CAMPO AGREGADO
    monto = models.DecimalField(
        max_digits=15, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Monto en pesos chilenos",
        null=True,
        blank=True
    )
    
    # Factores (8-19) - TODOS OPCIONALES
    factor_8 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 8 (0.0000 - 1.0000)"
    )
    factor_9 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 9 (0.0000 - 1.0000)"
    )
    factor_10 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 10 (0.0000 - 1.0000)"
    )
    factor_11 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 11 (0.0000 - 1.0000)"
    )
    factor_12 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 12 (0.0000 - 1.0000)"
    )
    factor_13 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 13 (0.0000 - 1.0000)"
    )
    factor_14 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 14 (0.0000 - 1.0000)"
    )
    factor_15 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 15 (0.0000 - 1.0000)"
    )
    factor_16 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 16 (0.0000 - 1.0000)"
    )
    factor_17 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 17 (0.0000 - 1.0000)"
    )
    factor_18 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 18 (0.0000 - 1.0000)"
    )
    factor_19 = models.DecimalField(
        max_digits=5, decimal_places=4, 
        null=True, blank=True,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('1'))],
        help_text="Factor 19 (0.0000 - 1.0000)"
    )
    
    # Auditoría
    creado_por = models.ForeignKey(
        'auth.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='calificaciones_creadas'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    modificado_por = models.ForeignKey(
        'auth.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='calificaciones_modificadas'
    )
    fecha_modificacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-fecha_creacion']
        unique_together = ['ejercicio', 'secuencia', 'rut_empresa']
        verbose_name = 'Calificación Tributaria'
        verbose_name_plural = 'Calificaciones Tributarias'
    
    def clean(self):
        """Validación personalizada: suma de factores <= 1.0"""
        super().clean()
        
        # Sanitizar RUT
        if self.rut_empresa:
            self.rut_empresa = self.rut_empresa.strip().upper()
        
        # Validar suma de factores
        factores = [
            self.factor_8, self.factor_9, self.factor_10, self.factor_11,
            self.factor_12, self.factor_13, self.factor_14, self.factor_15,
            self.factor_16, self.factor_17, self.factor_18, self.factor_19
        ]
        
        # Convertir None a 0 para la suma
        suma_factores = sum(f if f is not None else Decimal('0') for f in factores)
        
        if suma_factores > Decimal('1.0'):
            raise ValidationError({
                '__all__': f'La suma de todos los factores ({suma_factores}) no puede ser mayor a 1.0'
            })
    
    def save(self, *args, **kwargs):
        # Si usas identificador basado en secuencia, descomenta:
        # if not self.identificador:
        #     self.identificador = f"{self.ejercicio}-{str(self.secuencia).zfill(5)}"
        
        self.full_clean()  # Ejecutar validaciones antes de guardar
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.ejercicio}-{self.secuencia} | {self.razon_social}"
