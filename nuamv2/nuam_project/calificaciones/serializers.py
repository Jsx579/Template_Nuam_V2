# Prototipo/serializers.py
"""
Serializers para API REST
Convierte modelos Django a JSON y viceversa
"""
from rest_framework import serializers
from decimal import Decimal
from .models import (
    Rol, UsuarioFinal, Calificacion, Factor, 
    Log, Notificacion, ArchivoCarga
)
from .validators import CalificacionValidator


class RolSerializer(serializers.ModelSerializer):
    """Serializer para Rol"""
    class Meta:
        model = Rol
        fields = ['id', 'nombre', 'descripcion']


class UsuarioFinalSerializer(serializers.ModelSerializer):
    """Serializer para UsuarioFinal"""
    rol_nombre = serializers.CharField(source='rol.nombre', read_only=True)
    
    class Meta:
        model = UsuarioFinal
        fields = [
            'id', 'email', 'nombre', 'apellido', 'rut',
            'rol', 'rol_nombre', 'is_active', 'date_joined'
        ]
        extra_kwargs = {
            'password': {'write_only': True}
        }
    
    def create(self, validated_data):
        """Crear usuario con contraseña hasheada"""
        password = validated_data.pop('password', None)
        user = UsuarioFinal.objects.create(**validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user


class FactorSerializer(serializers.ModelSerializer):
    """Serializer para Factor con validaciones"""
    
    class Meta:
        model = Factor
        fields = [
            'id', 'calificacion',
            'factor_8', 'factor_9', 'factor_10', 'factor_11',
            'factor_12', 'factor_13', 'factor_14', 'factor_15', 'factor_16',
            'factor_17', 'factor_18', 'factor_19', 'factor_20', 'factor_21',
            'factor_22', 'factor_23', 'factor_24', 'factor_25', 'factor_26',
            'factor_27', 'factor_28', 'factor_29', 'factor_30', 'factor_31',
            'factor_32', 'factor_33', 'factor_34', 'factor_35', 'factor_36', 'factor_37'
        ]
    
    def validate(self, data):
        """Validación de suma de factores <= 1"""
        # Crear instancia temporal para validar
        factor_temp = Factor(**data)
        CalificacionValidator.validar_suma_factores(factor_temp)
        return data
    
    def to_representation(self, instance):
        """Formatear factores a 8 decimales"""
        ret = super().to_representation(instance)
        for key in ret:
            if key.startswith('factor_') and ret[key] is not None:
                ret[key] = f"{Decimal(ret[key]):.8f}"
        return ret


class CalificacionSerializer(serializers.ModelSerializer):
    """Serializer para Calificación"""
    usuario_creador_nombre = serializers.CharField(source='usuario_creador.email', read_only=True)
    origen_display = serializers.CharField(source='get_origen_display', read_only=True)
    
    class Meta:
        model = Calificacion
        fields = [
            'id', 'ejercicio', 'mercado', 'instrumento',
            'fecha_pago', 'secuencia', 'descripcion', 'dividendo', 'tipo_sociedad',
            'valor_historico', 'origen', 'origen_display',
            'usuario_creador', 'usuario_creador_nombre', 'fecha_creacion',
            'estado', 'observacion', 'factor_actualizacion'
        ]
        read_only_fields = ['creado_por', 'fecha_creacion', 'modificado_por', 'fecha_modificacion']


class CalificacionCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear Calificación con Factores"""
    factores = FactorSerializer(required=True)
    
    class Meta:
        model = Calificacion
        fields = [
            'ejercicio', 'mercado', 'instrumento', 'nemo',
            'fecha_pago', 'secuencia_evento', 'dividendo', 'tipo_sociedad',
            'valor_historico', 'anios_tributacion', 'origen', 'factores'
        ]
    
    def create(self, validated_data):
        """Crear Calificación con Factores en una transacción"""
        factores_data = validated_data.pop('factores')
        calificacion = Calificacion.objects.create(**validated_data)
        Factor.objects.create(calificacion=calificacion, **factores_data)
        return calificacion


class LogSerializer(serializers.ModelSerializer):
    """Serializer para Log"""
    usuario_email = serializers.CharField(source='usuario.email', read_only=True)
    
    class Meta:
        model = Log
        fields = [
            'id', 'usuario', 'usuario_email', 'accion',
            'fecha_hora', 'detalle_cambio'
        ]
        read_only_fields = ['fecha_hora']


class NotificacionSerializer(serializers.ModelSerializer):
    """Serializer para Notificación"""
    usuario_email = serializers.CharField(source='usuario.email', read_only=True)
    
    class Meta:
        model = Notificacion
        fields = [
            'id', 'usuario', 'usuario_email', 'tipo', 'mensaje',
            'fecha_envio', 'leida'
        ]
        read_only_fields = ['fecha_envio']


class ArchivoCargaSerializer(serializers.ModelSerializer):
    """Serializer para ArchivoCarga"""
    cargado_por_email = serializers.CharField(source='cargado_por.email', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    
    class Meta:
        model = ArchivoCarga
        fields = [
            'id', 'cargado_por', 'cargado_por_email', 'nombre_archivo',
            'fecha_carga', 'estado', 'estado_display', 'registros_procesados',
            'registros_exitosos', 'registros_fallidos', 'mensaje_error'
        ]
        read_only_fields = ['fecha_carga', 'cargado_por']


class CargaMasivaSerializer(serializers.Serializer):
    """Serializer para carga masiva de CSV"""
    archivo = serializers.FileField(
        help_text="Archivo CSV con calificaciones tributarias"
    )
    validar_solo = serializers.BooleanField(
        default=False,
        help_text="Si es True, solo valida sin guardar"
    )
    
    def validate_archivo(self, value):
        """Validar que sea un archivo CSV válido"""
        if not value.name.endswith('.csv'):
            raise serializers.ValidationError("El archivo debe ser CSV")
        
        if value.size > 10 * 1024 * 1024:  # 10MB
            raise serializers.ValidationError("El archivo excede 10MB")
        
        return value
