from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse
from .models import Calificacion
from .forms import CalificacionForm, CargaMasivaForm
from .utils import procesar_archivo_masivo
import logging

logger = logging.getLogger(__name__)

# Funciones auxiliares para verificar roles
def es_administrador(user):
    return user.is_superuser or user.groups.filter(name='Administrador').exists()

def es_corredor(user):
    return user.groups.filter(name='Corredor').exists()

def es_auditor(user):
    return user.groups.filter(name='Auditor').exists()

def puede_crear_editar(user):
    """Solo administradores y corredores pueden crear/editar"""
    return es_administrador(user) or es_corredor(user)


# ========== VISTAS PARA LISTAR ==========

@login_required
def listar_calificaciones(request):
    """Lista todas las calificaciones - Todos los roles pueden ver"""
    calificaciones = Calificacion.objects.select_related(
        'creado_por', 'modificado_por'
    ).all()
    
    # Filtros opcionales
    ejercicio_filtro = request.GET.get('ejercicio')
    rut_filtro = request.GET.get('rut')
    
    if ejercicio_filtro:
        calificaciones = calificaciones.filter(ejercicio=ejercicio_filtro)
    
    if rut_filtro:
        calificaciones = calificaciones.filter(rut_empresa__icontains=rut_filtro)
    
    context = {
        'calificaciones': calificaciones,
        'es_auditor': es_auditor(request.user),
        'puede_editar': puede_crear_editar(request.user)
    }
    
    return render(request, 'calificaciones/listar.html', context)


# ========== VISTAS PARA CREAR ==========

@login_required
@user_passes_test(puede_crear_editar, login_url='/sin-permisos/')
def crear_calificacion(request):
    """Crear calificación manual - Solo Admin y Corredor"""
    
    if request.method == 'POST':
        form = CalificacionForm(request.POST)
        
        if form.is_valid():
            try:
                with transaction.atomic():
                    calificacion = form.save(commit=False)
                    calificacion.creado_por = request.user
                    calificacion.save()
                    
                    messages.success(request, 'Calificación creada exitosamente')
                    logger.info(f'Calificación {calificacion.id} creada por {request.user.username}')
                    
                    return redirect('calificaciones:listar')
            
            except Exception as e:
                messages.error(request, f'Error al crear calificación: {str(e)}')
                logger.error(f'Error creando calificación: {str(e)}', exc_info=True)
        else:
            messages.error(request, 'Por favor corrija los errores en el formulario')
    
    else:
        form = CalificacionForm()
    
    return render(request, 'calificaciones/crear.html', {'form': form})


# ========== VISTAS PARA EDITAR ==========

@login_required
@user_passes_test(puede_crear_editar, login_url='/sin-permisos/')
def editar_calificacion(request, pk):
    """Editar calificación existente - Solo Admin y Corredor"""
    
    calificacion = get_object_or_404(Calificacion, pk=pk)
    
    if request.method == 'POST':
        form = CalificacionForm(request.POST, instance=calificacion)
        
        if form.is_valid():
            try:
                with transaction.atomic():
                    calificacion = form.save(commit=False)
                    calificacion.modificado_por = request.user
                    calificacion.save()
                    
                    messages.success(request, 'Calificación actualizada exitosamente')
                    logger.info(f'Calificación {calificacion.id} editada por {request.user.username}')
                    
                    return redirect('calificaciones:listar')
            
            except Exception as e:
                messages.error(request, f'Error al actualizar calificación: {str(e)}')
                logger.error(f'Error editando calificación {pk}: {str(e)}', exc_info=True)
        else:
            messages.error(request, 'Por favor corrija los errores en el formulario')
    
    else:
        form = CalificacionForm(instance=calificacion)
    
    context = {
        'form': form,
        'calificacion': calificacion,
        'editando': True
    }
    
    return render(request, 'calificaciones/editar.html', context)


# ========== VISTAS PARA ELIMINAR ==========

@login_required
@user_passes_test(puede_crear_editar, login_url='/sin-permisos/')
def eliminar_calificacion(request, pk):
    """Eliminar calificación - Solo Admin y Corredor"""
    
    calificacion = get_object_or_404(Calificacion, pk=pk)
    
    if request.method == 'POST':
        try:
            ejercicio = calificacion.ejercicio
            secuencia = calificacion.secuencia
            
            calificacion.delete()
            
            messages.success(
                request, 
                f'Calificación {ejercicio}-{secuencia} eliminada exitosamente'
            )
            logger.info(f'Calificación {pk} eliminada por {request.user.username}')
            
            return redirect('calificaciones:listar')
        
        except Exception as e:
            messages.error(request, f'Error al eliminar calificación: {str(e)}')
            logger.error(f'Error eliminando calificación {pk}: {str(e)}', exc_info=True)
            return redirect('calificaciones:listar')
    
    return render(request, 'calificaciones/confirmar_eliminar.html', {
        'calificacion': calificacion
    })


# ========== CARGA MASIVA ==========

@login_required
@user_passes_test(puede_crear_editar, login_url='/sin-permisos/')
def carga_masiva(request):
    """Carga masiva desde CSV/Excel - Solo Admin y Corredor"""
    
    if request.method == 'POST':
        form = CargaMasivaForm(request.POST, request.FILES)
        
        if form.is_valid():
            archivo = request.FILES['archivo']
            
            try:
                resultado = procesar_archivo_masivo(archivo, request.user)
                
                messages.success(
                    request,
                    f"Carga masiva completada: {resultado['exitosos']} registros creados, "
                    f"{resultado['errores']} errores"
                )
                
                if resultado['detalles_errores']:
                    for error in resultado['detalles_errores'][:10]:  # Mostrar primeros 10
                        messages.warning(request, error)
                
                logger.info(
                    f'Carga masiva por {request.user.username}: '
                    f'{resultado["exitosos"]} exitosos, {resultado["errores"]} errores'
                )
                
                return redirect('calificaciones:listar')
            
            except Exception as e:
                messages.error(request, f'Error procesando archivo: {str(e)}')
                logger.error(f'Error en carga masiva: {str(e)}', exc_info=True)
    
    else:
        form = CargaMasivaForm()
    
    return render(request, 'calificaciones/carga_masiva.html', {'form': form})


# ========== VISTA PARA AUDITOR ==========

@login_required
@user_passes_test(es_auditor, login_url='/sin-permisos/')
def panel_auditor(request):
    """Panel exclusivo para auditores - Solo lectura"""
    
    calificaciones = Calificacion.objects.select_related(
        'creado_por', 'modificado_por'
    ).all()[:100]  # Limitar a últimas 100
    
    # Estadísticas
    total = Calificacion.objects.count()
    ejercicios = Calificacion.objects.values_list('ejercicio', flat=True).distinct()
    
    context = {
        'calificaciones': calificaciones,
        'total_registros': total,
        'ejercicios_activos': list(ejercicios),
        'solo_lectura': True
    }
    
    return render(request, 'calificaciones/panel_auditor.html', context)


# ========== DETALLE ==========

@login_required
def detalle_calificacion(request, pk):
    """Ver detalle de una calificación - Todos pueden ver"""
    
    calificacion = get_object_or_404(
        Calificacion.objects.select_related('creado_por', 'modificado_por'),
        pk=pk
    )
    
    context = {
        'calificacion': calificacion,
        'puede_editar': puede_crear_editar(request.user)
    }
    
    return render(request, 'calificaciones/detalle.html', context)
