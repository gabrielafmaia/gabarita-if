from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from .models import Usuario


class CadastroForm(UserCreationForm):
    class Meta:
        model = Usuario
        fields = ["email"]

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.username = self.cleaned_data["email"]
        if commit:
            usuario.save()
            self.save_m2m()
        return usuario


class UsuarioCreationForm(UserCreationForm):
    class Meta:
        model = Usuario
        fields = ["first_name", "last_name", "email", "avatar"]


class UsuarioChangeForm(UserChangeForm):
    password = None
    
    class Meta:
        model = Usuario
        fields = ["first_name", "last_name", "email", "avatar"]