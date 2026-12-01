from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.shortcuts import render, redirect
from django.utils import timezone
from gabarita_if.models import RespostaQuestao
from gabarita_if.forms import *

@login_required
def redirecionar(request):
    if request.user.is_superuser:
        return redirect("dashboard:index")
    else:
        return render(request, "gabarita_if/index.html")

@login_required
def index(request):
    respostas = RespostaQuestao.objects.filter(usuario=request.user)
    total_respondidas = respostas.count()
    fuso_horario = timezone.get_current_timezone()
    respostas_por_dia = (
        respostas.annotate(dia=TruncDate("respondida_em", tzinfo=fuso_horario))
        .values("dia")
        .annotate(
            total=Count("pk"),
            acertos=Count("pk", filter=Q(acertou=True)),
        )
        .order_by("dia")
    )
    hoje = timezone.localdate()
    inicio_semana = hoje - timedelta(days=hoje.weekday())

    context = {
        "respondidas": total_respondidas,
        "acertos": respostas.filter(acertou=True).count(),
        "erros": respostas.filter(acertou=False).count(),
        "estudo_semanal_inicio": inicio_semana.isoformat(),
        "estudo_semanal_dados": [
            {
                "date": registro["dia"].isoformat(),
                "date_label": registro["dia"].strftime("%d/%m/%Y"),
                "total": registro["total"],
                "correct": registro["acertos"],
            }
            for registro in respostas_por_dia
        ],
    }

    return render(request, "gabarita_if/index.html", context)
