from django import forms
from django.contrib.auth.models import User, Group
from django.contrib.auth.forms import UserCreationForm
from .models import PerfilUsuario

class UsuarioCreateForm(UserCreationForm):
    """Formulario para crear usuarios con rol"""
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@nuam.cl'})
    )
    first_name = forms.CharField(
        required=True,
        label='Nombre',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Juan'})
    )
    last_name = forms.CharField(
        required=True,
        label='Apellido',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pérez'})
    )
    rol = forms.ChoiceField(
        choices=PerfilUsuario.ROLES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    telefono = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+56912345678'})
    )
    departamento = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Finanzas'})
    )
    is_staff = forms.BooleanField(
        required=False,
        label='Acceso al panel admin',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'usuario123'}),
        }
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.is_staff = self.cleaned_data.get('is_staff', False)
        
        if commit:
            user.save()
            
            # Asignar perfil y grupo
            rol = self.cleaned_data['rol']
            perfil, created = PerfilUsuario.objects.get_or_create(user=user)
            perfil.rol = rol
            perfil.telefono = self.cleaned_data.get('telefono', '')
            perfil.departamento = self.cleaned_data.get('departamento', '')
            perfil.save()
            
            # Asignar grupo según rol
            grupo_nombre = rol.capitalize()
            try:
                grupo = Group.objects.get(name=grupo_nombre)
                user.groups.clear()
                user.groups.add(grupo)
            except Group.DoesNotExist:
                pass
        
        return user


class UsuarioEditForm(forms.ModelForm):
    """Formulario para editar usuarios existentes"""
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    first_name = forms.CharField(
        required=True,
        label='Nombre',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        required=True,
        label='Apellido',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    rol = forms.ChoiceField(
        choices=PerfilUsuario.ROLES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    telefono = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    departamento = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    activo = forms.BooleanField(
        required=False,
        label='Usuario activo',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    is_staff = forms.BooleanField(
        required=False,
        label='Acceso al panel admin',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'is_active']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and hasattr(self.instance, 'perfil'):
            self.fields['rol'].initial = self.instance.perfil.rol
            self.fields['telefono'].initial = self.instance.perfil.telefono
            self.fields['departamento'].initial = self.instance.perfil.departamento
            self.fields['activo'].initial = self.instance.perfil.activo
        self.fields['is_staff'].initial = self.instance.is_staff
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = self.cleaned_data.get('is_staff', False)
        
        if commit:
            user.save()
            
            # Actualizar perfil
            perfil = user.perfil
            perfil.rol = self.cleaned_data['rol']
            perfil.telefono = self.cleaned_data.get('telefono', '')
            perfil.departamento = self.cleaned_data.get('departamento', '')
            perfil.activo = self.cleaned_data.get('activo', True)
            perfil.save()
            
            # Actualizar grupo
            grupo_nombre = self.cleaned_data['rol'].capitalize()
            try:
                grupo = Group.objects.get(name=grupo_nombre)
                user.groups.clear()
                user.groups.add(grupo)
            except Group.DoesNotExist:
                pass
        
        return user


class CambiarPasswordForm(forms.Form):
    """Formulario para que admin cambie password de cualquier usuario"""
    
    nueva_password = forms.CharField(
        label='Nueva Contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Mínimo 8 caracteres'})
    )
    confirmar_password = forms.CharField(
        label='Confirmar Contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    
    def clean(self):
        cleaned_data = super().clean()
        nueva = cleaned_data.get('nueva_password')
        confirmar = cleaned_data.get('confirmar_password')
        
        if nueva and confirmar and nueva != confirmar:
            raise forms.ValidationError('Las contraseñas no coinciden')
        
        if nueva and len(nueva) < 8:
            raise forms.ValidationError('La contraseña debe tener al menos 8 caracteres')
        
        return cleaned_data
