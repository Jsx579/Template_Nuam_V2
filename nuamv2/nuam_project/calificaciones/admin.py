from django.contrib import admin
from .models import Calificacion

@admin.register(Calificacion)
class CalificacionAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'ejercicio', 'secuencia', 'rut_empresa', 'razon_social', 
        'monto', 'creado_por', 'fecha_creacion'
    ]
    list_filter = ['ejercicio', 'fecha_creacion', 'creado_por']
    search_fields = ['rut_empresa', 'razon_social']
    readonly_fields = ['fecha_creacion', 'fecha_modificacion', 'creado_por', 'modificado_por']
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('ejercicio', 'secuencia', 'rut_empresa', 'razon_social', 'monto')
        }),
        ('Factores Tributarios', {
            'fields': (
                'factor_8', 'factor_9', 'factor_10', 'factor_11',
                'factor_12', 'factor_13', 'factor_14', 'factor_15',
                'factor_16', 'factor_17', 'factor_18', 'factor_19'
            ),
            'classes': ('collapse',)
        }),
        ('Auditoría', {
            'fields': ('creado_por', 'fecha_creacion', 'modificado_por', 'fecha_modificacion'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:  # Si es nuevo
            obj.creado_por = request.user
        else:  # Si es edición
            obj.modificado_por = request.user
        super().save_model(request, obj, form, change)
