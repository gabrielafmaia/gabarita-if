import django_filters as filters
from django import forms
from django.db.models import Q
from django.urls import reverse

from .models import Assunto, Disciplina, Fonte, Questao, RespostaQuestao


class AssuntoOptionMixin:
    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(
            name, value, label, selected, index, subindex, attrs
        )

        if hasattr(value, "instance"):
            option["attrs"]["data-disciplina-id"] = value.instance.disciplina_id

        return option


class AssuntoSelect(AssuntoOptionMixin, forms.Select):
    pass


class AssuntoMultipleSelect(AssuntoOptionMixin, forms.SelectMultiple):
    pass


def _anos_disponiveis():
    return Questao.objects.order_by().values_list("ano", flat=True).distinct()


class QuestaoFiltro(filters.FilterSet):
    STATUS_OPCOES = [
        ("respondidas", "Respondidas"),
        ("nao_respondidas", "Não Respondidas"),
        ("corretas", "Corretas"),
        ("incorretas", "Incorretas"),
    ]

    disciplina = filters.ModelMultipleChoiceFilter(
        label="Disciplinas",
        queryset=Disciplina.objects.all(),
    )
    assunto = filters.ModelMultipleChoiceFilter(
        label="Assuntos",
        queryset=Assunto.objects.none(),
        method="filtrar_assunto",
        widget=AssuntoMultipleSelect,
    )
    fonte = filters.ModelMultipleChoiceFilter(
        label="Fontes",
        queryset=Fonte.objects.all(),
    )
    ano = filters.MultipleChoiceFilter(
        label="Anos",
        choices=(),
        method="filtrar_ano",
    )
    dificuldade = filters.MultipleChoiceFilter(
        label="Dificuldades",
        choices=Questao._meta.get_field("dificuldade").choices,
    )
    status = filters.MultipleChoiceFilter(
        label="Status",
        choices=STATUS_OPCOES,
        method="filtrar_status",
    )

    class Meta:
        model = Questao
        fields = ["disciplina", "assunto", "fonte", "ano", "dificuldade", "codigo"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        getlist = getattr(self.data, "getlist", None)
        if getlist:
            disciplina_ids = getlist("disciplina")
            assunto_ids = getlist("assunto")
        else:
            disciplina_ids = self.data.get("disciplina", [])
            assunto_ids = self.data.get("assunto", [])
            disciplina_ids = (
                disciplina_ids if isinstance(disciplina_ids, (list, tuple))
                else [disciplina_ids]
            )
            assunto_ids = (
                assunto_ids if isinstance(assunto_ids, (list, tuple))
                else [assunto_ids]
            )

        assuntos_disponiveis = Assunto.objects.filter(
            disciplina_id__in=disciplina_ids
        )
        self.filters["assunto"].queryset = assuntos_disponiveis

        assuntos_disponiveis_ids = {
            str(assunto_id)
            for assunto_id in Assunto.objects.filter(
                pk__in=assunto_ids,
                disciplina_id__in=disciplina_ids,
            ).values_list("pk", flat=True)
        }
        assuntos_selecionados = [
            assunto_id
            for assunto_id in assunto_ids
            if str(assunto_id) in assuntos_disponiveis_ids
        ]
        if len(assuntos_selecionados) != len(assunto_ids):
            dados_filtrados = self.data.copy()
            if hasattr(dados_filtrados, "setlist"):
                dados_filtrados.setlist("assunto", assuntos_selecionados)
            else:
                dados_filtrados["assunto"] = assuntos_selecionados
            self.data = dados_filtrados

        self.filters["ano"].extra["choices"] = [
            (str(ano), str(ano)) for ano in _anos_disponiveis()
        ]

        for nome in (
            "disciplina",
            "assunto",
            "fonte",
            "ano",
            "dificuldade",
            "status",
        ):
            self.filters[nome].field.widget.attrs.update(
                {"class": "form-select", "size": 5}
            )

        self.filters["disciplina"].field.widget.attrs.update(
            {
                "data-htmx-assuntos": "true",
                "hx-get": reverse("gabarita_if:questoes"),
                "hx-trigger": "change",
                "hx-include": "closest form",
                "hx-target": "#filtro-assunto",
                "hx-swap": "outerHTML",
            }
        )

    def filtrar_ano(self, queryset, name, value):
        if value:
            return queryset.filter(ano__in=value)
        return queryset

    def filtrar_status(self, queryset, name, values):
        if not values:
            return queryset

        respostas = RespostaQuestao.objects.filter(
            usuario=self.request.user,
            tentativa=None,
            resposta_atual=True,
        )
        respondidas = respostas.values("questao_id")
        status_q = Q()

        if "respondidas" in values:
            status_q |= Q(pk__in=respondidas)
        if "nao_respondidas" in values:
            status_q |= ~Q(pk__in=respondidas)
        if "corretas" in values:
            status_q |= Q(
                pk__in=respostas.filter(acertou=True).values("questao_id")
            )
        if "incorretas" in values:
            status_q |= Q(
                pk__in=respostas.filter(acertou=False).values("questao_id")
            )

        return queryset.filter(status_q).distinct()

    def filtrar_assunto(self, queryset, name, values):
        if values:
            return queryset.filter(assunto__in=values).distinct()
        return queryset
