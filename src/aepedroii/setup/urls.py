from django.contrib import admin
from django.urls import path

from aepedroii.apps.home.views import index

# Personalizar os textos do Admin
admin.site.site_header = "Administração Agremiação Espírita Pedro II"
admin.site.site_title = "Agremiação Espírita Pedro II Admin"
admin.site.index_title = "Bem-vindo ao painel administrativo"

# Definição das URLs do projeto
urlpatterns = [
    path("admin/", admin.site.urls),
    path("", index, name="index"),
]
