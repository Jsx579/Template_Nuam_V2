# Prototipo/api_views.py
"""
ViewSets para API REST
Endpoints completos para todos los modelos
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
import logging

from .models import (
    Rol, UsuarioFinal, Calificacion, Factor,
    Log, Notificacion, ArchivoCarga
)
from .serializers import (
    RolSerializer, UsuarioFinalSerializer,
    CalificacionSerializer, CalificacionCreateSerializer,
    FactorSerializer, LogSerializer, NotificacionSerializer,
    ArchivoCargaSerializer, CargaMasivaSerializer
)
from .csv_processor import procesar_archivo_csv

logger = logging.getLogger(__name__)


class RolViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API para Roles (solo lectura)
    """
    queryset = Rol.objects.all()
    serializer_class = RolSerializer
    permission_classes = [IsAuthenticated]


class UsuarioFinalViewSet(viewsets.ModelViewSet):
    """
    API para Usuarios
    """
    queryset = UsuarioFinal.objects.all()
    serializer_class = UsuarioFinalSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['rol', 'is_active']
    search_fields = ['email', 'nombre', 'apellido', 'rut']
    
    def get_queryset(self):
        """Filtrar según rol del usuario"""
        user = self.request.user
        if user.rol and user.rol.nombre == 'Administrador':
            return UsuarioFinal.objects.all()
        return UsuarioFinal.objects.filter(id=user.id)


class CalificacionViewSet(viewsets.ModelViewSet):
    """
    API para Calificaciones
    Incluye carga masiva (HUN-107, HUN-108)
    """
    queryset = Calificacion.objects.select_related('usuario_creador').all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['ejercicio', 'mercado', 'origen']
    search_fields = ['instrumento', 'descripcion']
    ordering_fields = ['ejercicio', 'fecha_creacion']
    ordering = ['-fecha_creacion']
    
    def get_serializer_class(self):
        """Usar serializer apropiado según acción"""
        if self.action == 'create':
            return CalificacionCreateSerializer
        return CalificacionSerializer
    
    def perform_create(self, serializer):
        """Asignar usuario al crear"""
        serializer.save(usuario_creador=self.request.user)
        
        # Crear log
        Log.objects.create(
            usuario=self.request.user,
            accion='CREAR_CALIFICACION',
            detalle_cambio=f'Creada calificación {serializer.instance.id}'
        )
    
    def perform_update(self, serializer):
        """Asignar usuario al actualizar"""
        serializer.save()
        
        # Crear log
        Log.objects.create(
            usuario=self.request.user,
            accion='ACTUALIZAR_CALIFICACION',
            detalle_cambio=f'Actualizada calificación {serializer.instance.id}'
        )
    
    def perform_destroy(self, instance):
        """Log al eliminar"""
        Log.objects.create(
            usuario=self.request.user,
            accion='ELIMINAR_CALIFICACION',
            detalle_cambio=f'Eliminada calificación {instance.id} - {instance.instrumento}'
        )
        instance.delete()
    
    @action(detail=False, methods=['post'], url_path='carga-masiva')
    def carga_masiva(self, request):
        """
        Endpoint para carga masiva de CSV
        HUN-107, HUN-108: Carga masiva con validaciones
        """
        serializer = CargaMasivaSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        archivo = serializer.validated_data['archivo']
        validar_solo = serializer.validated_data.get('validar_solo', False)
        
        try:
            # Procesar archivo
            resultado = procesar_archivo_csv(archivo, request.user, validar_solo)
            
            # Crear registro de ArchivoCarga
            if not validar_solo:
                ArchivoCarga.objects.create(
                    cargado_por=request.user,
                    nombre_archivo=archivo.name,
                    estado='COMPLETADO' if resultado['success'] else 'ERROR',
                    registros_procesados=resultado['registros_procesados'],
                    registros_exitosos=resultado['registros_exitosos'],
                    registros_fallidos=resultado['registros_fallidos'],
                    mensaje_error='\n'.join(resultado['errores'][:10]) if resultado['errores'] else None
                )
            
            return Response(resultado, status=status.HTTP_200_OK)
        
        except Exception as e:
            logger.error(f"Error en carga masiva: {str(e)}")
            return Response({
                'success': False,
                'mensaje': f'Error procesando archivo: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def estadisticas(self, request):
        """Estadísticas de calificaciones"""
        total = Calificacion.objects.count()
        por_mercado = {}
        por_origen = {}
        
        for cal in Calificacion.objects.values('mercado').distinct():
            mercado = cal['mercado']
            por_mercado[mercado] = Calificacion.objects.filter(mercado=mercado).count()
        
        for cal in Calificacion.objects.values('origen').distinct():
            origen = cal['origen']
            por_origen[origen] = Calificacion.objects.filter(origen=origen).count()
        
        return Response({
            'total': total,
            'por_mercado': por_mercado,
            'por_origen': por_origen
        })


class FactorViewSet(viewsets.ModelViewSet):
    """API para Factores"""
    queryset = Factor.objects.all()
    serializer_class = FactorSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['calificacion']


class LogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API para Logs (solo lectura)
    """
    queryset = Log.objects.select_related('usuario').all()
    serializer_class = LogSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['usuario', 'accion']
    search_fields = ['detalle_cambio']
    ordering = ['-fecha_hora']
    
    def get_queryset(self):
        """Filtrar según rol"""
        user = self.request.user
        if user.rol and user.rol.nombre in ['Administrador', 'Auditor']:
            return Log.objects.all()
        return Log.objects.filter(usuario=user)


class NotificacionViewSet(viewsets.ModelViewSet):
    """API para Notificaciones"""
    queryset = Notificacion.objects.all()
    serializer_class = NotificacionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['leida', 'tipo']
    ordering = ['-fecha_envio']
    
    def get_queryset(self):
        """Solo notificaciones del usuario actual"""
        return Notificacion.objects.filter(usuario=self.request.user)
    
    @action(detail=True, methods=['post'])
    def marcar_leida(self, request, pk=None):
        """Marcar notificación como leída"""
        notificacion = self.get_object()
        notificacion.leida = True
        notificacion.save()
        return Response({'status': 'notificación marcada como leída'})
    
    @action(detail=False, methods=['post'])
    def marcar_todas_leidas(self, request):
        """Marcar todas como leídas"""
        Notificacion.objects.filter(usuario=request.user, leida=False).update(leida=True)
        return Response({'status': 'todas las notificaciones marcadas como leídas'})


class ArchivoCargaViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API para histórico de Archivos Cargados (solo lectura)
    """
    queryset = ArchivoCarga.objects.select_related('cargado_por').all()
    serializer_class = ArchivoCargaSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['estado', 'cargado_por']
    ordering = ['-fecha_carga']
    
    def get_queryset(self):
        """Filtrar según rol"""
        user = self.request.user
        if user.rol and user.rol.nombre in ['Administrador', 'Auditor']:
            return ArchivoCarga.objects.all()
        return ArchivoCarga.objects.filter(cargado_por=user)
