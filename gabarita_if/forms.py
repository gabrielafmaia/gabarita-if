import re

from django import forms
from .models import Assunto, Caderno, Fonte


class CadernoForm(forms.ModelForm):
    # Campos extras para os filtros da interface visual
    fonte = forms.ModelChoiceField(
        queryset=Fonte.objects.all(),
        required=False,
        empty_label='Fontes: Todas',
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'})
    )
    
    dificuldade = forms.MultipleChoiceField(
        choices=[
            ('Fácil', 'Fácil'),
            ('Média', 'Média'),
            ('Difícil', 'Difícil'),
        ],
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Caderno
        exclude = ['usuario', 'questoes', 'blocos', 'criado_em']
        widgets = {
            'nome': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Ex: Caderno de Erros',
                }
            ),
            'cor': forms.TextInput(
                attrs={
                    'type': 'color',
                    'class': 'form-control form-control-color w-100',
                    'style': 'height: 38px;',
                }
            ),
            'disciplina': forms.Select(attrs={'class': 'form-select form-select-sm'}),
            'assunto': forms.Select(attrs={'class': 'form-select form-select-sm'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status_questao"].required = False
        if self.instance and self.instance.pk:
            self.fields['fonte'].initial = self.instance.fonte_id
            self.fields['dificuldade'].initial = self.instance.dificuldade or []

    def clean_status_questao(self):
        return (
            self.cleaned_data.get("status_questao")
            or Caderno._meta.get_field("status_questao").get_default()
        )

    def clean(self):
        cleaned_data = super().clean()
        indices = {
            int(match.group(1))
            for key in self.data
            if (match := re.match(r"blocos\[(\d+)\]\[quantidade\]$", key))
        }

        for indice in indices:
            disciplina_id = self.data.get(f"blocos[{indice}][disciplina]")
            getlist = getattr(self.data, "getlist", None)
            assuntos = (
                getlist(f"blocos[{indice}][assuntos]")
                if getlist
                else self.data.get(f"blocos[{indice}][assuntos]", [])
            )
            if not isinstance(assuntos, (list, tuple)):
                assuntos = [assuntos]
            assuntos = [assunto for assunto in assuntos if assunto]
            if not assuntos:
                assunto = self.data.get(f"blocos[{indice}][assunto]")
                assuntos = [assunto] if assunto else []

            if assuntos and (
                not disciplina_id
                or Assunto.objects.filter(
                    pk__in=assuntos,
                    disciplina_id=disciplina_id,
                ).count() != len(set(assuntos))
            ):
                raise forms.ValidationError(
                    f"Os assuntos do bloco {indice + 1} devem pertencer "
                    "à disciplina selecionada."
                )

        return cleaned_data


class ComentarioForm(forms.Form):
    texto = forms.CharField(
        max_length=2000,
        strip=True,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Escreva um comentário",
                "maxlength": "2000",
            }
        ),
    )