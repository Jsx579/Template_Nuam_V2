from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.db.models import Q
from .models import PerfilUsuario
from .forms import UsuarioCreateForm, UsuarioEditForm, CambiarPasswordForm

def es_administrador(user):
    """Verifica si el usuario es administrador"""
    return user.is_superuser or user.groups.filter(name='Administrador').exists()


@login_required
@user_passes_test(es_administrador, login_url='/sin-permisos/')
def listar_usuarios(request):
    """Listar todos los usuarios - Solo Administrador"""
    
    usuarios = User.objects.select_related('perfil').all().order_by('-date_joined')
    
    # Búsqueda
    query = request.GET.get('q')
    if query:
        usuarios = usuarios.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        )
    
    # Filtro por rol
    rol_filtro = request.GET.get('rol')
    if rol_filtro:
        usuarios = usuarios.filter(perfil__rol=rol_filtro)
    
    context = {
        'usuarios': usuarios,
        'roles': PerfilUsuario.ROLES,
        'query': query,
        'rol_filtro': rol_filtro
    }
    
    return render(request, 'users/listar_usuarios.html', context)


@login_required
@user_passes_test(es_administrador, login_url='/sin-permisos/')
def crear_usuario(request):
    """Crear nuevo usuario - Solo Administrador"""
    
    if request.method == 'POST':
        form = UsuarioCreateForm(request.POST)
        
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Usuario {user.username} creado exitosamente')
            return redirect('users:listar_usuarios')
        else:
            messages.error(request, 'Por favor corrija los errores en el formulario')
    else:
        form = UsuarioCreateForm()
    
    return render(request, 'users/crear_usuario.html', {'form': form})


@login_required
@user_passes_test(es_administrador, login_url='/sin-permisos/')
def editar_usuario(request, pk):
    """Editar usuario existente - Solo Administrador"""
    
    usuario = get_object_or_404(User, pk=pk)
    
    if request.method == 'POST':
        form = UsuarioEditForm(request.POST, instance=usuario)
        
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Usuario {user.username} actualizado exitosamente')
            return redirect('users:listar_usuarios')
        else:
            messages.error(request, 'Por favor corrija los errores en el formulario')
    else:
        form = UsuarioEditForm(instance=usuario)
    
    context = {
        'form': form,
        'usuario': usuario
    }
    
    return render(request, 'users/editar_usuario.html', context)


@login_required
@user_passes_test(es_administrador, login_url='/sin-permisos/')
def eliminar_usuario(request, pk):
    """Eliminar usuario - Solo Administrador"""
    
    usuario = get_object_or_404(User, pk=pk)
    
    # Prevenir auto-eliminación
    if usuario == request.user:
        messages.error(request, 'No puedes eliminar tu propia cuenta')
        return redirect('users:listar_usuarios')
    
    if request.method == 'POST':
        username = usuario.username
        usuario.delete()
        messages.success(request, f'Usuario {username} eliminado exitosamente')
        return redirect('users:listar_usuarios')
    
    return render(request, 'users/confirmar_eliminar_usuario.html', {'usuario': usuario})


@login_required
@user_passes_test(es_administrador, login_url='/sin-permisos/')
def cambiar_password_usuario(request, pk):
    """Cambiar contraseña de un usuario - Solo Administrador"""
    
    usuario = get_object_or_404(User, pk=pk)
    
    if request.method == 'POST':
        form = CambiarPasswordForm(request.POST)
        
        if form.is_valid():
            nueva_password = form.cleaned_data['nueva_password']
            usuario.set_password(nueva_password)
            usuario.save()
            
            messages.success(request, f'Contraseña de {usuario.username} cambiada exitosamente')
            return redirect('users:listar_usuarios')
        else:
            messages.error(request, 'Por favor corrija los errores')
    else:
        form = CambiarPasswordForm()
    
    context = {
        'form': form,
        'usuario': usuario
    }
    
    return render(request, 'users/cambiar_password.html', context)


@login_required
@user_passes_test(es_administrador, login_url='/sin-permisos/')
def detalle_usuario(request, pk):
    """Ver detalle de un usuario - Solo Administrador"""
    
    usuario = get_object_or_404(User.objects.select_related('perfil'), pk=pk)
    
    # Obtener calificaciones creadas por este usuario
    from calificaciones.models import Calificacion
    calificaciones_creadas = Calificacion.objects.filter(creado_por=usuario).count()
    calificaciones_modificadas = Calificacion.objects.filter(modificado_por=usuario).count()
    
    context = {
        'usuario': usuario,
        'calificaciones_creadas': calificaciones_creadas,
        'calificaciones_modificadas': calificaciones_modificadas
    }
    
    return render(request, 'users/detalle_usuario.html', context)


@login_required
@user_passes_test(es_administrador, login_url='/sin-permisos/')
def gestionar_grupos(request):
    """Panel para gestionar grupos y permisos - Solo Administrador"""
    
    grupos = Group.objects.prefetch_related('permissions').all()
    
    context = {
        'grupos': grupos
    }
    
    return render(request, 'users/gestionar_grupos.html', context)
