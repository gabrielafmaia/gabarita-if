from datetime import timedelta

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, F, ExpressionWrapper, FloatField, Max
from django.db.models.functions import Coalesce, TruncDate
from django.utils import timezone
from gabarita_if.models import RespostaAvaliacao, RespostaQuestao

@login_required
def meu_desempenho(request):
    usuario = request.user
    total_respostas = RespostaQuestao.objects.filter(usuario=usuario).count()
    total_acertos = RespostaQuestao.objects.filter(usuario=usuario, acertou=True).count()
    total_erros = total_respostas - total_acertos
    percentual_acertos = round((total_acertos / total_respostas * 100), 1) if total_respostas > 0 else 0
    percentual_erros = round((total_erros / total_respostas * 100), 1) if total_respostas > 0 else 0
    desempenho_por_assunto = RespostaQuestao.objects.filter(
        usuario=usuario).values("questao__assunto__nome").annotate(
        total=Count("id"),
        acertos=Count("id", filter=Q(acertou=True))).annotate(
        percentual=ExpressionWrapper(F("acertos") * 100.0 / F("total"), output_field=FloatField())
    ).order_by("-percentual")
    respostas = RespostaQuestao.objects.filter(usuario=request.user)
    total_respondidas = respostas.count()

    tentativas = (
        RespostaAvaliacao.objects.filter(
            usuario=usuario,
            finalizada=True,
            avaliacao__isnull=False,
        )
        .annotate(
            total_questoes=Count(
                "respostaquestao__questao_id",
                filter=Q(respostaquestao__usuario=usuario),
                distinct=True,
            ),
            total_acertos_avaliacao=Count(
                "respostaquestao__questao_id",
                filter=Q(
                    respostaquestao__usuario=usuario,
                    respostaquestao__acertou=True,
                ),
                distinct=True,
            ),
            ultima_resposta_em=Max(
                "respostaquestao__respondida_em",
                filter=Q(respostaquestao__usuario=usuario),
            ),
        )
        .annotate(
            data_desempenho=Coalesce(
                "finalizada_em",
                "ultima_resposta_em",
                "iniciada_em",
            )
        )
        .select_related("avaliacao")
        .order_by("data_desempenho", "pk")
    )
    dados_avaliacoes = [
        {
            "titulo": tentativa.avaliacao.titulo,
            "ano": tentativa.avaliacao.ano,
            "data": (
                timezone.localtime(tentativa.data_desempenho).strftime("%d/%m/%Y")
                if tentativa.data_desempenho
                else ""
            ),
            "acertos": tentativa.total_acertos_avaliacao,
            "percentual": round(
                tentativa.total_acertos_avaliacao / tentativa.total_questoes * 100,
                1,
            ),
        }
        for tentativa in tentativas
        if tentativa.total_questoes
    ]

    respostas_por_dia = list(
        respostas.annotate(
            dia=TruncDate(
                "respondida_em",
                tzinfo=timezone.get_current_timezone(),
            )
        )
        .values("dia")
        .annotate(total=Count("pk"))
        .order_by("dia")
    )
    dados_questoes_dia = []
    if respostas_por_dia:
        totais_por_dia = {
            registro["dia"]: registro["total"]
            for registro in respostas_por_dia
        }
        dia = respostas_por_dia[0]["dia"]
        ultimo_dia = respostas_por_dia[-1]["dia"]
        while dia <= ultimo_dia:
            dados_questoes_dia.append(
                {
                    "data": dia.isoformat(),
                    "rotulo": dia.strftime("%d/%m/%Y"),
                    "total": totais_por_dia.get(dia, 0),
                }
            )
            dia += timedelta(days=1)

    context = {
        "total_respostas": total_respostas,
        "total_acertos": total_acertos,
        "total_erros": total_erros,
        "percentual_acertos": percentual_acertos,
        "percentual_erros": percentual_erros,
        "desempenho_por_assunto": desempenho_por_assunto,
        "respondidas": total_respondidas,
        "acertos": total_acertos,
        "erros": total_erros,
        "dados_acertos_erros": [total_acertos, total_erros],
        "dados_avaliacoes": dados_avaliacoes,
        "dados_questoes_dia": dados_questoes_dia,
    }
    
    return render(request, "gabarita_if/meu_desempenho.html", context)