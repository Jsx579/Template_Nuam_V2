# Prototipo/api_urls.py
"""
URLs para API REST
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import (
    RolViewSet, UsuarioFinalViewSet, CalificacionViewSet,
    FactorViewSet, LogViewSet, NotificacionViewSet, ArchivoCargaViewSet
)

# Router para endpoints estándar
router = DefaultRouter()
router.register(r'roles', RolViewSet, basename='rol')
router.register(r'usuarios', UsuarioFinalViewSet, basename='usuario')
router.register(r'calificaciones', CalificacionViewSet, basename='calificacion')
router.register(r'factores', FactorViewSet, basename='factor')
router.register(r'logs', LogViewSet, basename='log')
router.register(r'notificaciones', NotificacionViewSet, basename='notificacion')
router.register(r'archivos', ArchivoCargaViewSet, basename='archivo')

urlpatterns = [
    path('', include(router.urls)),
]
