import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import BadHeaderError, send_mail

logger = logging.getLogger(__name__)


def processar_formulario_invalido(request, form, context):
    """Processa um formulário inválido."""
    logger.warning("✗ Formulário inválido")
    logger.warning(f"Erros: {form.errors}")
    logger.warning(f"Non-field errors: {form.non_field_errors()}")

    messages.error(request, "❌ Por favor, corrija os erros no formulário.")
    context["form"] = form
    return context


def processar_formulario_valido(request, form):
    """Processa um formulário válido."""
    dados_form = {
        "name": form.cleaned_data["name"],
        "email": form.cleaned_data["email"],
        "phone": form.cleaned_data["phone"],
        "assunto": form.cleaned_data["assunto"],
        "mensagem": form.cleaned_data["mensagem"],
    }

    logger.info(
        f"Dados do formulário - Nome: {dados_form['name']}, Email: {dados_form['email']}, Assunto: {dados_form['assunto']}"
    )

    # Processar envio de e-mails
    sucesso, erro = processar_envio_emails(dados_form)

    if sucesso:
        messages.success(
            request, "✅ Mensagem enviada com sucesso! Entraremos em contato em breve."
        )
        return True, None  # Sucesso, sem erro
    else:
        return False, erro


def formatar_assunto(assunto_valor):
    """Mapeia o valor do assunto para texto legível."""
    assunto_map = {
        "info": "Informações sobre atividades",
        "help": "Preciso de ajuda",
        "donation": "Doações",
        "volunteer": "Quero ser voluntário",
        "other": "Outro",
    }
    return assunto_map.get(assunto_valor, assunto_valor)


def preparar_conteudo_email(dados_form):
    """Prepara o conteúdo do e-mail a ser enviado."""
    assunto_display = formatar_assunto(dados_form["assunto"])

    # Corpo do e-mail em texto
    message = f"""
Nova mensagem recebida através do site:

Nome: {dados_form["name"]}
E-mail: {dados_form["email"]}
Telefone: {dados_form["phone"]}
Assunto: {assunto_display}

Mensagem:
{dados_form["mensagem"]}

---
Esta mensagem foi enviada através do formulário de contato do site.
"""

    # Corpo do e-mail em HTML
    html_message = f"""
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6;">
    <h2>Nova mensagem recebida através do site</h2>
    <p><strong>Nome:</strong> {dados_form["name"]}</p>
    <p><strong>E-mail:</strong> {dados_form["email"]}</p>
    <p><strong>Telefone:</strong> {dados_form["phone"]}</p>
    <p><strong>Assunto:</strong> {assunto_display}</p>
    <hr>
    <h3>Mensagem:</h3>
    <p>{dados_form["mensagem"].replace(chr(10), "<br>")}</p>
    <hr>
    <p style="color: #666; font-size: 12px;">
        Esta mensagem foi enviada através do formulário de contato do site.
    </p>
</body>
</html>
"""

    return {
        "assunto_display": assunto_display,
        "subject": f"Contato Site AEPII: {assunto_display}",
        "message": message,
        "html_message": html_message,
    }


def enviar_email_administrador(dados_form):
    """Envia e-mail para o administrador."""
    try:
        conteudo_email = preparar_conteudo_email(dados_form)

        logger.info(f"Iniciando envio de e-mail de {dados_form['name']} ({dados_form['email']})")

        email_sent = send_mail(
            subject=conteudo_email["subject"],
            message=conteudo_email["message"],
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.CONTACT_EMAIL],
            html_message=conteudo_email["html_message"],
            fail_silently=False,
        )

        logger.info(f"Resultado send_mail para admin: {email_sent}")

        if email_sent:
            logger.info(f"✓ E-mail para administrador enviado para {settings.CONTACT_EMAIL}")
            return True, None
        else:
            logger.warning("⚠ send_mail retornou 0 para administrador")
            return False, "Falha no envio do e-mail"

    except BadHeaderError as e:
        logger.error(f"✗ BadHeaderError: {e}")
        return False, "Cabeçalho inválido no e-mail."
    except Exception as e:
        logger.error(f"✗ Erro ao enviar e-mail para administrador: {str(e)}")
        return False, str(e)


def enviar_email_confirmacao(dados_form):
    """Envia e-mail de confirmação para o usuário."""
    try:
        if not dados_form["email"]:
            return True, None  # Não há e-mail para enviar confirmação

        conteudo_email = preparar_conteudo_email(dados_form)

        confirmation_sent = send_mail(
            subject="Confirmação de recebimento - Agremiação Espírita Pedro II",
            message=f"""Prezado(a) {dados_form["name"]},

Recebemos sua mensagem através do nosso site. Agradecemos pelo contato!

Entraremos em contato em breve.

Sua mensagem:
Assunto: {conteudo_email["assunto_display"]}
Mensagem: {dados_form["mensagem"]}

Com amor e caridade,
Equipe Agremiação Espírita Pedro II""",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[dados_form["email"]],
            fail_silently=False,
        )

        if confirmation_sent:
            logger.info(f"✓ E-mail de confirmação enviado para {dados_form['email']}")
            return True, None
        else:
            logger.warning("⚠ send_mail retornou 0 para confirmação")
            return False, "Falha no envio da confirmação"

    except Exception as e:
        logger.error(f"✗ Erro ao enviar confirmação: {e}")
        return False, str(e)


def processar_envio_emails(dados_form):
    """Processa o envio de todos os e-mails relacionados ao formulário."""
    # Enviar para administrador
    sucesso_admin, erro_admin = enviar_email_administrador(dados_form)

    if not sucesso_admin:
        return False, erro_admin

    # Enviar confirmação para usuário
    sucesso_confirmacao, erro_confirmacao = enviar_email_confirmacao(dados_form)

    # Se a confirmação falhar, ainda consideramos o envio principal como bem-sucedido
    # mas logamos o erro da confirmação
    if not sucesso_confirmacao:
        logger.warning(f"Confirmação não enviada: {erro_confirmacao}")

    return True, None
