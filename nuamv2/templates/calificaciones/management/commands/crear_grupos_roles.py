"""
Script para crear grupos de usuarios y permisos
Ejecutar: python manage.py shell < crear_grupos_roles.py
"""

from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from calificaciones.models import Calificacion

def crear_grupos():
    """Crea los grupos Administrador, Corredor y Auditor"""
    
    # Obtener permisos del modelo Calificacion
    content_type = ContentType.objects.get_for_model(Calificacion)
    
    permisos = {
        'add': Permission.objects.get(codename='add_calificacion', content_type=content_type),
        'change': Permission.objects.get(codename='change_calificacion', content_type=content_type),
        'delete': Permission.objects.get(codename='delete_calificacion', content_type=content_type),
        'view': Permission.objects.get(codename='view_calificacion', content_type=content_type),
    }
    
    # Grupo Administrador (todos los permisos)
    admin_group, created = Group.objects.get_or_create(name='Administrador')
    if created:
        admin_group.permissions.set(permisos.values())
        print("✓ Grupo 'Administrador' creado con todos los permisos")
    else:
        print("- Grupo 'Administrador' ya existe")
    
    # Grupo Corredor (crear, editar, eliminar, ver)
    corredor_group, created = Group.objects.get_or_create(name='Corredor')
    if created:
        corredor_group.permissions.set(permisos.values())
        print("✓ Grupo 'Corredor' creado con permisos de CRUD")
    else:
        print("- Grupo 'Corredor' ya existe")
    
    # Grupo Auditor (solo ver)
    auditor_group, created = Group.objects.get_or_create(name='Auditor')
    if created:
        auditor_group.permissions.set([permisos['view']])
        print("✓ Grupo 'Auditor' creado con permisos de solo lectura")
    else:
        print("- Grupo 'Auditor' ya existe")
    
    print("\n✅ Grupos y permisos configurados correctamente")

if __name__ == '__main__':
    crear_grupos()
