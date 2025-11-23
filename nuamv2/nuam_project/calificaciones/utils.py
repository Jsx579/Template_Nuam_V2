"""
Utilidades para procesamiento de carga masiva
Soporta CSV y Excel con validaciones completas
"""

import csv
import io
from decimal import Decimal, InvalidOperation
from django.db import transaction
from .models import Calificacion
import openpyxl
import logging

logger = logging.getLogger(__name__)


def validar_rut(rut):
    """Valida y limpia formato RUT chileno"""
    if not rut:
        return None
    
    # Limpiar
    rut = str(rut).replace('.', '').replace(' ', '').upper().strip()
    
    # Validar formato básico
    if '-' not in rut:
        return None
    
    return rut


def validar_numero_positivo(valor, campo):
    """Valida que un valor sea numérico y positivo"""
    if valor is None or valor == '':
        return None
    
    try:
        numero = int(valor) if campo in ['ejercicio', 'secuencia'] else Decimal(str(valor))
        if numero < 0:
            raise ValueError(f"{campo} no puede ser negativo")
        return numero
    except (ValueError, InvalidOperation):
        raise ValueError(f"{campo} debe ser un número válido")


def validar_factor(valor, numero_factor):
    """Valida que un factor esté entre 0 y 1"""
    if valor is None or valor == '':
        return None
    
    try:
        factor = Decimal(str(valor))
        if factor < 0 or factor > 1:
            raise ValueError(f"Factor {numero_factor} debe estar entre 0 y 1")
        return factor
    except (ValueError, InvalidOperation):
        raise ValueError(f"Factor {numero_factor} debe ser un número válido")


def procesar_fila_csv(fila, usuario):
    """
    Procesa una fila del CSV/Excel y crea una calificación
    
    Formato esperado:
    ejercicio,secuencia,rut_empresa,razon_social,monto,factor_8,...,factor_19
    """
    
    try:
        # Validar campos obligatorios
        ejercicio = validar_numero_positivo(fila.get('ejercicio'), 'ejercicio')
        secuencia = validar_numero_positivo(fila.get('secuencia'), 'secuencia')
        rut_empresa = validar_rut(fila.get('rut_empresa'))
        razon_social = fila.get('razon_social', '').strip()
        
        if not all([ejercicio, secuencia, rut_empresa, razon_social]):
            raise ValueError("Faltan campos obligatorios: ejercicio, secuencia, rut_empresa, razon_social")
        
        # Validar rangos
        if ejercicio < 2000 or ejercicio > 2100:
            raise ValueError("Ejercicio debe estar entre 2000 y 2100")
        
        if secuencia < 1:
            raise ValueError("Secuencia debe ser mayor a 0")
        
        # Monto (opcional)
        monto = validar_numero_positivo(fila.get('monto'), 'monto')
        
        # Factores (todos opcionales)
        factores = {}
        suma_factores = Decimal('0')
        
        for i in range(8, 20):
            factor_key = f'factor_{i}'
            factor_value = validar_factor(fila.get(factor_key), i)
            
            if factor_value is not None:
                factores[factor_key] = factor_value
                suma_factores += factor_value
        
        # Validar suma de factores
        if suma_factores > Decimal('1.0'):
            raise ValueError(f"La suma de factores ({suma_factores}) excede 1.0")
        
        # Crear calificación
        calificacion = Calificacion(
            ejercicio=ejercicio,
            secuencia=secuencia,
            rut_empresa=rut_empresa,
            razon_social=razon_social,
            monto=monto,
            creado_por=usuario,
            **factores
        )
        
        # Validar antes de guardar
        calificacion.full_clean()
        calificacion.save()
        
        return {'exito': True, 'registro': calificacion}
    
    except Exception as e:
        return {
            'exito': False, 
            'error': f"Fila {fila.get('ejercicio', '?')}-{fila.get('secuencia', '?')}: {str(e)}"
        }


def procesar_csv(archivo, usuario):
    """Procesa archivo CSV"""
    
    resultados = {
        'exitosos': 0,
        'errores': 0,
        'detalles_errores': []
    }
    
    try:
        # Leer CSV
        contenido = archivo.read().decode('utf-8-sig')  # Maneja BOM
        csv_file = io.StringIO(contenido)
        reader = csv.DictReader(csv_file)
        
        # Validar encabezados
        campos_requeridos = ['ejercicio', 'secuencia', 'rut_empresa', 'razon_social']
        if not all(campo in reader.fieldnames for campo in campos_requeridos):
            raise ValueError(f"El CSV debe contener al menos: {', '.join(campos_requeridos)}")
        
        # Procesar cada fila
        with transaction.atomic():
            for idx, fila in enumerate(reader, start=2):  # Fila 2 (después del header)
                resultado = procesar_fila_csv(fila, usuario)
                
                if resultado['exito']:
                    resultados['exitosos'] += 1
                else:
                    resultados['errores'] += 1
                    resultados['detalles_errores'].append(
                        f"Línea {idx}: {resultado['error']}"
                    )
        
        return resultados
    
    except Exception as e:
        logger.error(f"Error procesando CSV: {str(e)}", exc_info=True)
        raise ValueError(f"Error leyendo CSV: {str(e)}")


def procesar_excel(archivo, usuario):
    """Procesa archivo Excel (.xlsx, .xls)"""
    
    resultados = {
        'exitosos': 0,
        'errores': 0,
        'detalles_errores': []
    }
    
    try:
        # Leer Excel
        workbook = openpyxl.load_workbook(archivo, data_only=True)
        sheet = workbook.active
        
        # Obtener encabezados (primera fila)
        headers = [cell.value for cell in sheet[1]]
        
        # Validar encabezados
        campos_requeridos = ['ejercicio', 'secuencia', 'rut_empresa', 'razon_social']
        if not all(campo in headers for campo in campos_requeridos):
            raise ValueError(f"El Excel debe contener al menos: {', '.join(campos_requeridos)}")
        
        # Procesar cada fila
        with transaction.atomic():
            for idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
                # Convertir fila a diccionario
                fila_dict = dict(zip(headers, row))
                
                # Saltar filas vacías
                if not any(fila_dict.values()):
                    continue
                
                resultado = procesar_fila_csv(fila_dict, usuario)
                
                if resultado['exito']:
                    resultados['exitosos'] += 1
                else:
                    resultados['errores'] += 1
                    resultados['detalles_errores'].append(
                        f"Fila {idx}: {resultado['error']}"
                    )
        
        return resultados
    
    except Exception as e:
        logger.error(f"Error procesando Excel: {str(e)}", exc_info=True)
        raise ValueError(f"Error leyendo Excel: {str(e)}")


def procesar_archivo_masivo(archivo, usuario):
    """
    Función principal para procesar carga masiva
    Detecta automáticamente el formato y procesa
    """
    
    nombre = archivo.name.lower()
    
    if nombre.endswith('.csv'):
        return procesar_csv(archivo, usuario)
    elif nombre.endswith(('.xlsx', '.xls')):
        return procesar_excel(archivo, usuario)
    else:
        raise ValueError("Formato de archivo no soportado")
