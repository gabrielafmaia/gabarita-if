import io
from datetime import datetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import render_to_string
from django.utils import timezone
from xhtml2pdf import pisa
from gabarita_if.filters import QuestaoFiltro
from gabarita_if.models import (
    Assunto,
    Avaliacao,
    Caderno,
    Disciplina,
    Fonte,
    Questao,
    RespostaQuestao,
)
from random import shuffle


@login_required
def questoes(request):
    if request.method == "POST":
        questao_id = request.POST.get("questao_id")

        # Refazer questão
        if request.POST.get("refazer"):
            RespostaQuestao.objects.filter(
                usuario=request.user,
                questao_id=questao_id,
                tentativa=None,
                resposta_atual=True,
            ).update(resposta_atual=False)

        else:
            alternativa_escolhida = request.POST.get("alternativa")

            if questao_id and alternativa_escolhida:
                try:
                    questao = Questao.objects.get(id=questao_id)

                    RespostaQuestao.objects.get_or_create(
                        usuario=request.user,
                        questao=questao,
                        tentativa=None,
                        resposta_atual=True,
                        defaults={
                            "alternativa_escolhida": alternativa_escolhida,
                            "acertou": (
                                alternativa_escolhida
                                == questao.alternativa_correta
                            ),
                        },
                    )

                except Questao.DoesNotExist:
                    messages.error(
                        request,
                        "⚠️ Esta questão não está mais disponível.",
                    )

        if getattr(request, "htmx", False) and questao_id:
            questao = get_object_or_404(Questao, id=questao_id)
            questao.resposta = RespostaQuestao.objects.filter(
                usuario=request.user,
                questao=questao,
                tentativa=None,
                resposta_atual=True,
            ).first()
            context = {"object": questao}
            if request.POST.get("questoes_area_estudante"):
                filtro = QuestaoFiltro(
                    request.GET,
                    queryset=Questao.objects.all(),
                    request=request,
                )
                context.update(
                    {
                        "objects": Paginator(
                            filtro.qs.order_by("id"), 1
                        ).get_page(request.GET.get("p")),
                        "questoes_area_estudante": True,
                    }
                )
            return render(
                request,
                "gabarita_if/partials/_questao_resposta.html",
                context,
            )

    filtro = QuestaoFiltro(
        request.GET,
        queryset=Questao.objects.all(),
        request=request,
    )

    if (
        request.htmx
        and request.headers.get("HX-Target") == "filtro-assunto"
    ):
        return render(
            request,
            "gabarita_if/partials/_filtro_assunto.html",
            {"filtro": filtro},
        )

    questoes = filtro.qs.order_by("id")

    # 1 questão por página
    paginator = Paginator(questoes, 1)

    numero_da_pagina = request.GET.get("p")
    questoes_paginadas = paginator.get_page(numero_da_pagina)

    for questao in questoes_paginadas:
        questao.resposta = RespostaQuestao.objects.filter(
            usuario=request.user,
            questao=questao,
            tentativa=None,
            resposta_atual=True,
        ).first()

    context = {
        "titulo_pagina": "Questões",
        "subtitulo_pagina": (
            "Aqui você pode resolver todas as questões "
            "disponíveis no Gabarita."
        ),
        "partial": "gabarita_if/partials/_card_questao.html",
        "filtro": filtro,
        "objects": questoes_paginadas,
        "questoes_area_estudante": True,
    }

    if request.htmx and not request.htmx.boosted:
        return render(
            request,
            "gabarita_if/partials/questoes_lista.html",
            context,
        )

    return render(request, "listar.html", context)


@login_required
def gerar_pdf_questoes(request):
    """Gera PDF com todas as questões filtradas."""

    assunto_ids = request.GET.getlist("assunto")

    if not assunto_ids:
        messages.error(
            request,
            "⚠️ Selecione um ASSUNTO nos filtros para exportar o PDF!",
        )
        return redirect("gabarita_if:questoes")

    if not request.GET:
        messages.warning(
            request,
            "Por favor, aplique filtros antes de exportar o PDF.",
        )
        return redirect("gabarita_if:questoes")

    filtro = QuestaoFiltro(
        request.GET,
        queryset=Questao.objects.all(),
        request=request,
    )

    questoes = filtro.qs.order_by("id")

    if not questoes.exists():
        messages.warning(
            request,
            "Nenhuma questão encontrada com os filtros selecionados.",
        )
        return redirect("gabarita_if:questoes")

    # Busca respostas do usuário
    for questao in questoes:
        questao.resposta = RespostaQuestao.objects.filter(
            usuario=request.user,
            questao=questao,
            tentativa=None,
            resposta_atual=True,
        ).first()

    # Filtros aplicados
    filtros_aplicados = {}

    for parametro, modelo, rotulo in (
        ("disciplina", Disciplina, "Disciplina"),
        ("assunto", Assunto, "Assunto"),
        ("fonte", Fonte, "Fonte"),
    ):
        ids = request.GET.getlist(parametro)
        if ids:
            nomes_por_id = {
                str(obj.pk): str(obj)
                for obj in modelo.objects.filter(pk__in=ids)
            }
            filtros_aplicados[rotulo] = ", ".join(
                nomes_por_id.get(str(pk), f"ID {pk}") for pk in ids
            )

    anos = request.GET.getlist("ano")
    if anos:
        filtros_aplicados["Ano"] = ", ".join(anos)

    dificuldades = request.GET.getlist("dificuldade")
    if dificuldades:
        dificuldade_map = dict(
            Questao._meta.get_field("dificuldade").choices
        )
        filtros_aplicados["Dificuldade"] = ", ".join(
            dificuldade_map.get(valor, valor) for valor in dificuldades
        )

    status_map = dict(QuestaoFiltro.STATUS_OPCOES)
    statuses = request.GET.getlist("status")
    if statuses:
        filtros_aplicados["Status"] = ", ".join(
            status_map.get(status, status) for status in statuses
        )

    codigo = request.GET.get("codigo")

    if codigo:
        filtros_aplicados["Código"] = codigo

    html_string = render_to_string(
        "pdf/questoes_pdf.html",
        {
            "questoes": questoes,
            "usuario": request.user,
            "filtros_aplicados": filtros_aplicados,
            "total_questoes": questoes.count(),
            "data_geracao": datetime.now(),
        },
    )

    response = HttpResponse(
        content_type="application/pdf"
    )

    assunto_ids_validos = Assunto.objects.filter(
        pk__in=assunto_ids
    ).values_list("pk", flat=True)
    filename = (
        f"questoes_assunto_"
        f"{'_'.join(str(pk) for pk in assunto_ids_validos)}_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="{filename}"'
    )

    pisa_status = pisa.CreatePDF(
        io.BytesIO(html_string.encode("UTF-8")),
        dest=response,
    )

    if pisa_status.err:
        return HttpResponse(
            f"Erro ao gerar PDF: {pisa_status.err}",
            status=500,
        )

    return response


@login_required
def gerar_pdf_avaliacao(request, pk):
    avaliacao = get_object_or_404(
        Avaliacao,
        pk=pk,
    )

    questoes = avaliacao.questoes.all()

    html = render_to_string(
        "pdf/avaliacao_pdf.html",
        {
            "avaliacao": avaliacao,
            "questoes": questoes,
        },
    )

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="{avaliacao.titulo}.pdf"'
    )

    pisa.CreatePDF(
        html,
        dest=response,
    )

    return response


@login_required
def baixar_pdf_questao(request, questao_codigo):
    questao = get_object_or_404(
        Questao,
        codigo=questao_codigo,
    )

    template_path = "pdf/questao_unica_pdf.html"

    context = {
        "questao": questao,
    }

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="questao_{questao.codigo}.pdf"'
    )

    html = render_to_string(
        template_path,
        context,
    )

    pisa_status = pisa.CreatePDF(
        html,
        dest=response,
    )

    if pisa_status.err:
        return HttpResponse(
            "Erro ao gerar o PDF",
            status=500,
        )

    return response


@login_required
def baixar_caderno(request, pk):
    caderno = get_object_or_404(
        Caderno,
        pk=pk,
        usuario=request.user,
    )

    questoes = caderno.questoes.all()

    html_string = render_to_string(
        "pdf/questoes_pdf.html",
        {
            "questoes": questoes,
            "usuario": request.user,
            "total_questoes": questoes.count(),
            "data_geracao": timezone.now(),
            "filtros_aplicados": {
                "Caderno": caderno.nome,
            },
        },
    )

    response = HttpResponse(
        content_type="application/pdf"
    )

    filename = (
        f"caderno_{pk}_"
        f"{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="{filename}"'
    )

    pisa_status = pisa.CreatePDF(
        io.BytesIO(html_string.encode("UTF-8")),
        dest=response,
    )

    if pisa_status.err:
        return HttpResponse(
            f"Erro ao gerar PDF: {pisa_status.err}",
            status=500,
        )

    return response


@login_required
def baixar_avaliacao(request, pk):
    avaliacao = get_object_or_404(
        Avaliacao,
        pk=pk,
    )

    questoes = avaliacao.questoes.all()

    html_string = render_to_string(
        "pdf/questoes_pdf.html",
        {
            "questoes": questoes,
            "usuario": request.user,
            "total_questoes": questoes.count(),
            "data_geracao": timezone.now(),
            "filtros_aplicados": {
                "Avaliação": avaliacao.titulo,
            },
        },
    )

    response = HttpResponse(
        content_type="application/pdf"
    )

    filename = (
        f"avaliacao_{pk}_"
        f"{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="{filename}"'
    )

    pisa_status = pisa.CreatePDF(
        io.BytesIO(html_string.encode("UTF-8")),
        dest=response,
    )

    if pisa_status.err:
        return HttpResponse(
            f"Erro ao gerar PDF: {pisa_status.err}",
            status=500,
        )

    return response


@login_required
def baixar_questao(request, pk):
    questao = get_object_or_404(
        Questao,
        pk=pk,
    )

    html_string = render_to_string(
        "pdf/questoes_pdf.html",
        {
            "questoes": [questao],
            "usuario": request.user,
            "total_questoes": 1,
            "data_geracao": timezone.now(),
            "filtros_aplicados": {
                "ID da Questão": questao.id,
            },
        },
    )

    response = HttpResponse(
        content_type="application/pdf"
    )

    filename = (
        f"questao_{pk}_"
        f"{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="{filename}"'
    )

    pisa_status = pisa.CreatePDF(
        io.BytesIO(html_string.encode("UTF-8")),
        dest=response,
    )

    if pisa_status.err:
        return HttpResponse(
            f"Erro ao gerar PDF: {pisa_status.err}",
            status=500,
        )

    return response


@login_required
def criar_caderno(request):

    # Importa o formulário
    from gabarita_if.forms import CadernoForm

    if request.method == "POST":

        form = CadernoForm(request.POST)

        if form.is_valid():

            # Cria o caderno sem salvar ainda
            caderno = form.save(commit=False)

            # Define o usuário logado
            caderno.usuario = request.user

            # Salva o caderno
            caderno.save()

            # Pega os dados do formulário
            disciplina = form.cleaned_data["disciplina"]
            assunto = form.cleaned_data["assunto"]
            quantidade = form.cleaned_data["quantidade"]
            dificuldades = form.cleaned_data["dificuldade"]

           
            questoes = Questao.objects.filter(
                disciplina=disciplina,
            )

            # Se escolheu um assunto
            if assunto:
                questoes = questoes.filter(
                    assunto=assunto,
                )

            # Se escolheu uma ou mais dificuldades
            if dificuldades:
                questoes = questoes.filter(
                    dificuldade__in=dificuldades,
                )

            
            total_disponivel = questoes.count()

            if total_disponivel < quantidade:

                # Remove o caderno que foi criado
                caderno.delete()

                form.add_error(
                    None,
                    (
                        "Não existem questões suficientes para "
                        "os filtros selecionados. Foram encontradas "
                        f"{total_disponivel} questões, mas você "
                        f"pediu {quantidade}."
                    ),
                )

                return render(
                    request,
                    "gabarita_if/criar_caderno.html",
                    {
                        "form": form,
                    },
                )

            questoes_selecionadas = list(questoes)

            # Embaralha para selecionar questões aleatórias
            shuffle(questoes_selecionadas)

            questoes_selecionadas = (
                questoes_selecionadas[:quantidade]
            )

            
            caderno.questoes.set(
                questoes_selecionadas
            )

            messages.success(
                request,
                f"Caderno criado com {quantidade} questões!",
            )

            return redirect(
                "gabarita_if:baixar_caderno",
                pk=caderno.pk,
            )

    else:

        form = CadernoForm()

    return render(
        request,
        "gabarita_if/criar_caderno.html",
        {
            "form": form,
        },
    )
