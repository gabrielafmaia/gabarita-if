from django import forms
from django.urls import reverse
from gabarita_if.models import *
from gabarita_if.filters import AssuntoMultipleSelect


class QuestaoForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        disciplina_id = self["disciplina"].value()
        if hasattr(disciplina_id, "pk"):
            disciplina_id = disciplina_id.pk

        assunto = self.fields["assunto"]
        assunto.queryset = (
            Assunto.objects.filter(disciplina_id=disciplina_id)
            if disciplina_id
            else Assunto.objects.none()
        )
        if disciplina_id:
            assunto.empty_label = "---------"
            assunto.widget.attrs.pop("disabled", None)
        else:
            assunto.empty_label = "Selecione uma disciplina primeiro"
            assunto.widget.attrs["disabled"] = True

        self.fields["disciplina"].widget.attrs.update(
            {
                "data-htmx-assuntos": "true",
                "hx-get": reverse("dashboard:ajax-assuntos-questao"),
                "hx-trigger": "change",
                "hx-target": "#assunto-field",
                "hx-swap": "innerHTML",
            }
        )

    class Meta:
        model = Questao
        fields = "__all__"
        widgets = {
            "disciplina": forms.Select(attrs={"class": "form-select"}),
            "assunto": AssuntoMultipleSelect(attrs={"class": "form-select"}),
            "dificuldade": forms.Select(attrs={"class": "form-select"}),
            "fonte": forms.Select(attrs={"class": "form-select"}),
            "ano": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Ex: 2026",
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        disciplina = cleaned_data.get("disciplina")
        assuntos = cleaned_data.get("assunto", [])

        if disciplina and any(
            assunto.disciplina_id != disciplina.id for assunto in assuntos
        ):
            self.add_error(
                "assunto",
                "Selecione um assunto pertencente à disciplina escolhida.",
            )

        return cleaned_data


class AvaliacaoForm(forms.ModelForm):
    ano = forms.IntegerField(
        label="Ano",
        widget=forms.NumberInput(attrs={
            'placeholder': 'Ex: 2026',
            'class': 'form-control',
        })
    )

    class Meta:
        model = Avaliacao
        exclude = ("questoes", "blocos")

    def clean(self):
        cleaned_data = super().clean()
        from gabarita_if.models import Assunto
        import re
        indices = sorted({
            int(match.group(1)) for key in self.data
            if (match := re.match(r"blocos\[(\d+)\]\[disciplina\]$", key))
        })
        if (
            indices
            and self.instance
            and self.instance.pk
            and not self.instance.blocos
            and all(
                not self.data.get(f"blocos[{index}][disciplina]")
                and not self.data.get(f"blocos[{index}][assunto]")
                for index in indices
            )
        ):
            return cleaned_data
        if not indices and not (self.instance and self.instance.pk):
            raise forms.ValidationError("Adicione ao menos um bloco de questões.")
        for index in indices:
            disciplina = self.data.get(f"blocos[{index}][disciplina]")
            getlist = getattr(self.data, "getlist", None)
            assuntos = (
                getlist(f"blocos[{index}][assuntos]")
                if getlist
                else self.data.get(f"blocos[{index}][assuntos]", [])
            )
            if not isinstance(assuntos, (list, tuple)):
                assuntos = [assuntos]
            assuntos = [assunto for assunto in assuntos if assunto]
            if not assuntos:
                assunto = self.data.get(f"blocos[{index}][assunto]")
                assuntos = [assunto] if assunto else []
            if not disciplina:
                raise forms.ValidationError(f"Informe uma disciplina no bloco {index + 1}.")
            if assuntos and Assunto.objects.filter(
                pk__in=assuntos, disciplina_id=disciplina
            ).count() != len(set(assuntos)):
                raise forms.ValidationError(f"O assunto do bloco {index + 1} não pertence à disciplina selecionada.")
            ano = self.data.get(f"blocos[{index}][ano]", "")
            if ano and (not ano.isdigit() or not 1900 <= int(ano) <= 2100):
                raise forms.ValidationError(f"Informe um ano válido no bloco {index + 1}.")
        return cleaned_data


class TextoApoioForm(forms.ModelForm):
    class Meta:
        model = TextoApoio
        fields = "__all__"
