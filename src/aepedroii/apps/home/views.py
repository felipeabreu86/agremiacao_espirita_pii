import logging

from django.contrib import messages
from django.shortcuts import redirect, render

from aepedroii.apps.avisos.models import Avisos
from aepedroii.apps.home.forms import EmailForm
from aepedroii.utils.email import processar_formulario_invalido, processar_formulario_valido

logger = logging.getLogger(__name__)


def obter_contexto_base():
    """Retorna o contexto básico da página inicial."""
    avisos_notificacoes = Avisos.objects.ativos()

    return {
        "nome_pagina": "Agremiação Espírita Pedro II",
        "avisos_notificacoes": avisos_notificacoes,
    }


def index(request):
    """View principal da página inicial."""
    context = obter_contexto_base()

    # Processar requisições GET
    if request.method == "GET":
        context["form"] = EmailForm()
        return render(request, "index.html", context)

    # Processar requisições POST
    if request.method == "POST":
        form = EmailForm(request.POST)
        logger.info(f"POST recebido. Form válido: {form.is_valid()}")

        if form.is_valid():
            sucesso, erro = processar_formulario_valido(request, form)

            if sucesso:
                return redirect("/#contact")
            else:
                messages.error(
                    request,
                    f"❌ Erro ao enviar mensagem: {erro}. Por favor, tente novamente mais tarde.",
                )
                context["form"] = form
        else:
            context = processar_formulario_invalido(request, form, context)

    return render(request, "index.html", context)
