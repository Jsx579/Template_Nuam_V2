# 🏢 NUAM - Sistema de Calificaciones Tributarias

Sistema Django para gestión de calificaciones tributarias empresariales con roles diferenciados y carga masiva.

## ✨ Características Implementadas

### ✅ Funcionalidades Completadas

- **Roles de Usuario**
  - ✅ Administrador: acceso completo
  - ✅ Corredor: crear, editar, eliminar calificaciones
  - ✅ Auditor: solo lectura y auditoría

- **CRUD Completo de Calificaciones**
  - ✅ Crear calificaciones manuales
  - ✅ Editar calificaciones existentes
  - ✅ Eliminar calificaciones (con confirmación)
  - ✅ Listar y filtrar calificaciones
  - ✅ Ver detalle completo

- **Carga de Montos**
  - ✅ Campo monto en formulario manual
  - ✅ Campo monto en carga masiva
  - ✅ Validación de montos (no negativos)

- **Factores Tributarios**
  - ✅ Factores 8-19 OPCIONALES (no obligatorios)
  - ✅ Validación suma ≤ 1.0
  - ✅ Permite carga parcial de factores

- **Identificador Único**
  - ✅ Auto incremental (ID de Django)
  - 🔧 Opción comentada para basado en secuencia

- **Validaciones y Sanitización**
  - ✅ Evita texto en campos numéricos
  - ✅ Impide valores negativos
  - ✅ Verifica rangos permitidos
  - ✅ Formato correcto de RUT
  - ✅ Validación de suma de factores

- **Carga Masiva**
  - ✅ Soporte CSV y Excel (.xlsx, .xls)
  - ✅ Validación por fila
  - ✅ Reporte de errores detallado
  - ✅ Plantillas descargables

- **Auditoría**
  - ✅ Registro de quién creó cada calificación
  - ✅ Registro de quién modificó
  - ✅ Timestamps de creación y modificación
  - ✅ Panel exclusivo para auditores


### 2. Crear entorno virtual
python -m venv env
env\Scripts\activate


### 3. Instalar dependencias
pip install -r requirements.txt


### 4. Crear directorios necesarios
mkdir -p logs static/templates media staticfiles


### 5. Configurar base de datos
python manage.py makemigrations
python manage.py migrate


### 6. Crear grupos de roles
python manage.py crear_grupos


### 7. Crear superusuario
python manage.py createsuperuser


### 8. Ejecutar servidor
python manage.py runserver

Acceder a: `http://127.0.0.1:8000`

## 👥 Usuarios de Prueba

Crear usuarios de prueba ejecutando en `python manage.py shell`:

from django.contrib.auth.models import User, Group

Admin
admin = User.objects.create_user('admin', 'admin@nuam.cl', 'admin123', is_staff=True)
admin.groups.add(Group.objects.get(name='Administrador'))

Corredor
corredor = User.objects.create_user('corredor', 'corredor@nuam.cl', 'corredor123')
corredor.groups.add(Group.objects.get(name='Corredor'))

Auditor
auditor = User.objects.create_user('auditor', 'auditor@nuam.cl', 'auditor123')
auditor.groups.add(Group.objects.get(name='Auditor'))


## 🧪 Ejecutar Tests
python manage.py test calificaciones


## 📊 Estructura del Proyecto
Template_Prototipo_Nuam_V1/
├── calificaciones/
│ ├── management/
│ │ └── commands/
│ │ └── crear_grupos.py
│ ├── migrations/
│ ├── templates/
│ │ └── calificaciones/
│ │ ├── listar.html
│ │ ├── crear.html
│ │ ├── editar.html
│ │ ├── detalle.html
│ │ ├── carga_masiva.html
│ │ ├── panel_auditor.html
│ │ └── confirmar_eliminar.html
│ ├── templatetags/
│ │ ├── init.py
│ │ └── custom_tags.py
│ ├── tests/
│ │ ├── init.py
│ │ ├── test_models.py
│ │ ├── test_views.py
│ │ └── test_forms.py
│ ├── init.py
│ ├── admin.py
│ ├── forms.py
│ ├── models.py
│ ├── urls.py
│ ├── utils.py
│ └── views.py
├── nuam_project/
│ ├── settings.py
│ └── urls.py
├── static/
│ └── templates/
│ ├── plantilla_carga_masiva.csv
│ └── plantilla_carga_masiva.xlsx
├── templates/
│ ├── base.html
│ └── sin_permisos.html
├── logs/
├── media/
├── requirements.txt
└── README.md


## 📝 Formato de Carga Masiva

### CSV
ejercicio,secuencia,rut_empresa,razon_social,monto,factor_8,factor_9,...,factor_19
2025,1,12345678-9,Empresa Demo SpA,1000000.00,0.1500,0.2000,,,0.3000


### Campos
- **Obligatorios**: ejercicio, secuencia, rut_empresa, razon_social
- **Opcionales**: monto, factor_8 a factor_19

## 🔒 Permisos por Rol

| Funcionalidad | Administrador | Corredor | Auditor |
|--------------|---------------|----------|---------|
| Listar       | ✅ | ✅ | ✅ |
| Ver Detalle  | ✅ | ✅ | ✅ |
| Crear        | ✅ | ✅ | ❌ |
| Editar       | ✅ | ✅ | ❌ |
| Eliminar     | ✅ | ✅ | ❌ |
| Carga Masiva | ✅ | ✅ | ❌ |
| Panel Admin  | ✅ | ❌ | ❌ |

## 🐛 Correcciones Realizadas

1. ✅ Rol auditor implementado con panel exclusivo
2. ✅ Campo monto agregado (manual y masiva)
3. ✅ Factores opcionales (no obligatorios)
4. ✅ Identificador único definido (auto incremental)
5. ✅ Validaciones completas implementadas
6. ✅ Editar y eliminar calificaciones funcionando

## 📄 Licencia

Proyecto académico - NUAM Holding Regional 2025

# Instalación
python -m venv env
env\Scripts\activate
pip install -r requirements.txt

# Configurar BD (editar settings.py manualmente)
python manage.py makemigrations
python manage.py migrate

# Inicializar
python inicializar_proyecto.py
python manage.py createsuperuser

# Ejecutar
python manage.py runserver

# Tests Backend
pytest

# Tests Frontend
pytest -m selenium

# Todos los tests
pytest -v --cov=Prototipo
