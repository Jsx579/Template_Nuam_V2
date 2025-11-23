"""
Template tags personalizados para calificaciones
"""
from django import template

register = template.Library()

@register.filter
def getattr(obj, attr):
    """Obtiene un atributo de un objeto dinámicamente"""
    return getattr(obj, attr, None)

@register.filter
def get_item(dictionary, key):
    """Obtiene un item de un diccionario"""
    if dictionary:
        return dictionary.get(key)
    return None

@register.filter
def attr(field_name, suffix):
    """Concatena strings para nombres de campos dinámicos"""
    return f"{field_name}{suffix}"
