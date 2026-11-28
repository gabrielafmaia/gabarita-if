from html import unescape

from django.contrib.auth import get_user_model
from django.http import QueryDict
from django.test import RequestFactory, TestCase
from django.urls import reverse

from .filters import QuestaoFiltro
from .models import (
    Assunto,
    Disciplina,
    Fonte,
    Questao,
    RespostaQuestao,
)


class QuestaoFiltroTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="aluno",
            email="aluno@example.com",
            password="senha-segura",
        )
        self.matematica = Disciplina.objects.create(nome="Matemática")
        self.fisica = Disciplina.objects.create(nome="Física")
        self.geometria = Assunto.objects.create(
            nome="Geometria",
            disciplina=self.matematica,
        )
        self.cinematica = Assunto.objects.create(
            nome="Cinemática",
            disciplina=self.fisica,
        )
        self.trigonometria = Assunto.objects.create(
            nome="Trigonometria",
            disciplina=self.matematica,
        )
        self.ifrn = Fonte.objects.create(nome="IFRN")
        self.meta_ifrn = Fonte.objects.create(nome="Meta IFRN")

    def criar_questao(self, disciplina, assunto, fonte, ano, dificuldade="Média"):
        return Questao.objects.create(
            ano=ano,
            disciplina=disciplina,
            assunto=assunto,
            fonte=fonte,
            dificuldade=dificuldade,
            enunciado="<p>Enunciado de teste</p>",
            gabarito_comentado="<p>Resolução de teste</p>",
            alternativa_a="A",
            alternativa_b="B",
            alternativa_c="C",
            alternativa_d="D",
            alternativa_correta="A",
        )

    def criar_filtro(self, selecoes):
        dados = QueryDict("", mutable=True)
        for campo, valores in selecoes.items():
            if not isinstance(valores, (list, tuple)):
                valores = [valores]
            dados.setlist(campo, [str(valor) for valor in valores])

        request = RequestFactory().get(
            f"{reverse('gabarita_if:questoes')}?{dados.urlencode()}"
        )
        request.user = self.user
        return QuestaoFiltro(
            request.GET,
            queryset=Questao.objects.all(),
            request=request,
        )

    def test_multiple_values_combine_with_or_within_and_and_between_categories(self):
        questao_geometria = self.criar_questao(
            self.matematica, self.geometria, self.ifrn, 2023, "Fácil"
        )
        questao_cinematica = self.criar_questao(
            self.fisica, self.cinematica, self.meta_ifrn, 2024, "Difícil"
        )
        self.criar_questao(
            self.fisica, self.trigonometria, self.ifrn, 2024, "Média"
        )

        filtro = self.criar_filtro(
            {
                "disciplina": [self.matematica.pk, self.fisica.pk],
                "assunto": [self.geometria.pk, self.cinematica.pk],
                "ano": ["2023", "2024"],
                "fonte": [self.ifrn.pk, self.meta_ifrn.pk],
                "dificuldade": ["Fácil", "Difícil"],
            }
        )

        self.assertTrue(filtro.form.is_valid(), filtro.form.errors)
        self.assertCountEqual(
            filtro.qs.values_list("pk", flat=True),
            [questao_geometria.pk, questao_cinematica.pk],
        )

    def test_subjects_are_limited_to_selected_disciplines_and_stale_values_removed(self):
        questao_matematica = self.criar_questao(
            self.matematica, self.geometria, self.ifrn, 2023
        )
        self.criar_questao(
            self.fisica, self.cinematica, self.meta_ifrn, 2024
        )

        filtro = self.criar_filtro(
            {
                "disciplina": [self.matematica.pk],
                "assunto": [self.geometria.pk, self.cinematica.pk],
            }
        )

        self.assertTrue(filtro.form.is_valid(), filtro.form.errors)
        self.assertEqual(
            [assunto.pk for assunto in filtro.form.cleaned_data["assunto"]],
            [self.geometria.pk],
        )
        self.assertEqual(list(filtro.qs), [questao_matematica])

        filtro = self.criar_filtro(
            {
                "disciplina": [self.matematica.pk, self.fisica.pk],
                "assunto": [self.geometria.pk, self.cinematica.pk],
            }
        )
        self.assertEqual(filtro.qs.count(), 2)

    def test_multiple_statuses_use_or_and_do_not_duplicate_questions(self):
        correta = self.criar_questao(
            self.matematica, self.geometria, self.ifrn, 2023
        )
        incorreta = self.criar_questao(
            self.fisica, self.cinematica, self.meta_ifrn, 2024
        )
        nao_respondida = self.criar_questao(
            self.matematica, self.trigonometria, self.ifrn, 2024
        )
        for questao, acertou in ((correta, True), (incorreta, False)):
            RespostaQuestao.objects.create(
                usuario=self.user,
                questao=questao,
                alternativa_escolhida="A",
                acertou=acertou,
            )
        RespostaQuestao.objects.create(
            usuario=self.user,
            questao=correta,
            alternativa_escolhida="A",
            acertou=True,
        )

        filtro = self.criar_filtro(
            {"status": ["corretas", "incorretas"]}
        )
        self.assertCountEqual(
            filtro.qs.values_list("pk", flat=True),
            [correta.pk, incorreta.pk],
        )

        filtro = self.criar_filtro(
            {"status": ["respondidas", "nao_respondidas"]}
        )
        self.assertCountEqual(
            filtro.qs.values_list("pk", flat=True),
            [correta.pk, incorreta.pk, nao_respondida.pk],
        )

    def test_htmx_subject_refresh_and_pagination_preserve_multiple_filters(self):
        primeira = self.criar_questao(
            self.matematica, self.geometria, self.ifrn, 2023
        )
        segunda = self.criar_questao(
            self.fisica, self.cinematica, self.meta_ifrn, 2024
        )
        self.client.force_login(self.user)
        url = reverse("gabarita_if:questoes")

        resposta = self.client.get(
            url,
            {
                "disciplina": [self.matematica.pk, self.fisica.pk],
                "assunto": [self.geometria.pk, self.cinematica.pk],
                "ano": ["2023", "2024"],
                "fonte": [self.ifrn.pk, self.meta_ifrn.pk],
            },
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.context["objects"].paginator.count, 2)
        conteudo = unescape(resposta.content.decode())
        self.assertIn(
            f"disciplina={self.matematica.pk}&disciplina={self.fisica.pk}",
            conteudo,
        )
        self.assertIn(f"assunto={self.geometria.pk}&assunto={self.cinematica.pk}", conteudo)
        self.assertIn("ano=2023&ano=2024", conteudo)
        self.assertIn(f"fonte={self.ifrn.pk}&fonte={self.meta_ifrn.pk}", conteudo)
        self.assertIn(str(primeira.pk), conteudo)
        self.assertIn(str(segunda.pk), conteudo)

        resposta = self.client.get(
            url,
            {
                "disciplina": [self.matematica.pk],
                "assunto": [self.geometria.pk, self.cinematica.pk],
            },
            HTTP_HX_REQUEST="true",
            HTTP_HX_TARGET="filtro-assunto",
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, f'value="{self.geometria.pk}"')
        self.assertNotContains(resposta, f'value="{self.cinematica.pk}"')

    def test_clear_filters_returns_unfiltered_results_and_empty_selections(self):
        self.criar_questao(
            self.matematica, self.geometria, self.ifrn, 2023
        )
        self.criar_questao(
            self.fisica, self.cinematica, self.meta_ifrn, 2024
        )
        self.client.force_login(self.user)

        resposta = self.client.get(
            reverse("gabarita_if:questoes"),
            HTTP_HX_REQUEST="true",
            HTTP_HX_BOOSTED="true",
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.context["objects"].paginator.count, 2)
        self.assertEqual(
            resposta.context["filtro"].form["disciplina"].value(),
            [],
        )
