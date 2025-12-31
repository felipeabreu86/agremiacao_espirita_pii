from django.contrib import admin

from aepedroii.apps.avisos.models import Avisos


@admin.register(Avisos)
class AvisosAdmin(admin.ModelAdmin):
    # Ordenar por data_criacao em ordem decrescente (mais recentes primeiro)
    ordering = ["-data_criacao"]

    # Campos a serem exibidos na grade de listagem
    list_display = ["titulo", "tipo_aviso", "data_criacao", "data_evento", "is_active"]

    # Adicionar filtros laterais
    list_filter = ["data_criacao", "data_evento", "is_active", "tipo_aviso"]

    # Campos de busca
    search_fields = ["titulo", "descricao", "mais_informacoes"]
