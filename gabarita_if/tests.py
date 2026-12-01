from datetime import date, datetime
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from gabarita_if.models import (
    Disciplina,
    Fonte,
    Questao,
    RespostaAvaliacao,
    RespostaQuestao,
)


class EstudoSemanalTests(TestCase):
    def setUp(self):
        usuario_model = get_user_model()
        self.usuario = usuario_model.objects.create_user(
            username="estudante",
            email="estudante@example.com",
            password="senha-teste",
        )
        self.outro_usuario = usuario_model.objects.create_user(
            username="outro",
            email="outro@example.com",
            password="senha-teste",
        )
        disciplina = Disciplina.objects.create(nome="Matemática")
        fonte = Fonte.objects.create(nome="Fonte de teste")
        self.questao = Questao.objects.create(
            ano=2026,
            disciplina=disciplina,
            fonte=fonte,
            dificuldade="Média",
            enunciado="Enunciado",
            gabarito_comentado="Comentário",
            alternativa_a="A",
            alternativa_b="B",
            alternativa_c="C",
            alternativa_d="D",
            alternativa_correta="A",
        )
        self.client.force_login(self.usuario)

    def criar_resposta(self, usuario, momento, acertou, tentativa=None, atual=True):
        resposta = RespostaQuestao.objects.create(
            usuario=usuario,
            questao=self.questao,
            alternativa_escolhida="A" if acertou else "B",
            acertou=acertou,
            tentativa=tentativa,
            resposta_atual=atual,
        )
        respondida_em = timezone.make_aware(
            datetime.combine(momento, datetime.min.time()).replace(hour=12),
            timezone.get_current_timezone(),
        )
        RespostaQuestao.objects.filter(pk=resposta.pk).update(respondida_em=respondida_em)

    @patch("gabarita_if.views.main.timezone.localdate", return_value=date(2026, 11, 30))
    def test_home_disponibiliza_historico_agregado_e_isolado_por_usuario(self, _):
        self.criar_resposta(self.usuario, date(2026, 11, 30), True, atual=False)
        avaliacao = RespostaAvaliacao.objects.create(
            usuario=self.usuario,
            finalizada=True,
        )
        self.criar_resposta(
            self.usuario,
            date(2026, 11, 30),
            False,
            tentativa=avaliacao,
        )
        self.criar_resposta(self.usuario, date(2026, 12, 1), True)
        self.criar_resposta(self.outro_usuario, date(2026, 12, 1), True)

        response = self.client.get(reverse("gabarita_if:index"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["estudo_semanal_inicio"], "2026-11-30")
        dados = response.context["estudo_semanal_dados"]
        self.assertEqual(dados[0]["total"], 2)
        self.assertEqual(dados[0]["correct"], 1)
        self.assertEqual(dados[1]["total"], 1)
        self.assertEqual(len(dados), 2)
        self.assertContains(response, 'id="dados-estudo-semanal"')

    def test_home_exige_autenticacao(self):
        self.client.logout()

        response = self.client.get(reverse("gabarita_if:index"))

        self.assertEqual(response.status_code, 302)

    def test_home_sem_historico_disponibiliza_lista_vazia(self):
        response = self.client.get(reverse("gabarita_if:index"))

        self.assertEqual(response.context["estudo_semanal_dados"], [])

    def test_meu_desempenho_usa_dados_do_template_e_script_global(self):
        response = self.client.get(reverse("gabarita_if:meu-desempenho"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="dados-acertos-erros"')
        self.assertContains(response, 'id="dados-avaliacoes"')
        self.assertContains(response, 'id="dados-questoes-dia"')
        self.assertNotContains(response, "meu_desempenho.js")