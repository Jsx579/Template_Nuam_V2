from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from calificaciones.models import Calificacion

class Command(BaseCommand):
    help = 'Crea los grupos de usuarios (Administrador, Corredor, Auditor)'

    def handle(self, *args, **kwargs):
        # Obtener permisos
        content_type = ContentType.objects.get_for_model(Calificacion)
        
        permisos = {
            'add': Permission.objects.get(codename='add_calificacion', content_type=content_type),
            'change': Permission.objects.get(codename='change_calificacion', content_type=content_type),
            'delete': Permission.objects.get(codename='delete_calificacion', content_type=content_type),
            'view': Permission.objects.get(codename='view_calificacion', content_type=content_type),
        }
        
        # Administrador
        admin_group, created = Group.objects.get_or_create(name='Administrador')
        admin_group.permissions.set(permisos.values())
        self.stdout.write(self.style.SUCCESS('✓ Grupo Administrador configurado'))
        
        # Corredor
        corredor_group, created = Group.objects.get_or_create(name='Corredor')
        corredor_group.permissions.set(permisos.values())
        self.stdout.write(self.style.SUCCESS('✓ Grupo Corredor configurado'))
        
        # Auditor
        auditor_group, created = Group.objects.get_or_create(name='Auditor')
        auditor_group.permissions.set([permisos['view']])
        self.stdout.write(self.style.SUCCESS('✓ Grupo Auditor configurado'))
        
        self.stdout.write(self.style.SUCCESS('\n✅ Todos los grupos creados correctamente'))
