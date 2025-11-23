from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    # Gestión de usuarios
    path('', views.listar_usuarios, name='listar_usuarios'),
    path('crear/', views.crear_usuario, name='crear_usuario'),
    path('editar/<int:pk>/', views.editar_usuario, name='editar_usuario'),
    path('eliminar/<int:pk>/', views.eliminar_usuario, name='eliminar_usuario'),
    path('detalle/<int:pk>/', views.detalle_usuario, name='detalle_usuario'),
    path('password/<int:pk>/', views.cambiar_password_usuario, name='cambiar_password'),
    
    # Gestión de grupos
    path('grupos/', views.gestionar_grupos, name='gestionar_grupos'),
]
