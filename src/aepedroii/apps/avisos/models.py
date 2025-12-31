import logging

from django.core.cache import cache
from django.db import models

from aepedroii.utils.constants import CACHE_AVISOS_ATIVOS_KEY

logger = logging.getLogger(__name__)

TIPO_AVISO_CHOICES = [
    ("IMPORTANTE", "Importante"),
    ("AVISO", "Aviso"),
    ("FERIADO", "Feriado"),
    ("INFORMACAO", "Informação"),
    ("URGENTE", "Urgente"),
    ("EVENTO", "Evento"),
]


class AvisosManager(models.Manager):
    """Manager customizado para o modelo Avisos."""

    def ativos(self, use_cache=True):
        """Retorna todos os avisos ativos, com cache opcional."""
        if not use_cache:
            return self.get_queryset().filter(is_active=True).order_by("-data_criacao")

        avisos = cache.get(CACHE_AVISOS_ATIVOS_KEY)

        if avisos is None:
            avisos = list(self.get_queryset().filter(is_active=True).order_by("-data_criacao"))
            cache.set(CACHE_AVISOS_ATIVOS_KEY, avisos)
            logger.debug("Cache de avisos atualizado")

        return avisos

    def invalidar_cache(self):
        """Invalida o cache de avisos ativos."""
        cache.delete(CACHE_AVISOS_ATIVOS_KEY)
        logger.info("Cache de avisos invalidado")


class Avisos(models.Model):
    """Modelo para armazenar avisos ou notificações."""

    titulo = models.CharField(verbose_name="Título", max_length=200)

    descricao = models.TextField(verbose_name="Descrição", max_length=2000)

    mais_informacoes = models.TextField(
        verbose_name="Mais Informações sobre o aviso",
        max_length=2000,
        null=True,
        blank=True,
    )

    data_criacao = models.DateTimeField(verbose_name="Data da criação", auto_now_add=True)

    data_evento = models.DateTimeField(verbose_name="Data do evento", null=True, blank=True)

    tipo_aviso = models.CharField(
        verbose_name="Tipo de Aviso",
        max_length=20,
        choices=TIPO_AVISO_CHOICES,
        default="AVISO",
    )

    is_active = models.BooleanField(verbose_name="Ativo", default=True)

    # Manager customizado
    objects = AvisosManager()

    class Meta:
        verbose_name = "Aviso"
        verbose_name_plural = "Avisos"
        db_table = "avisos_notificacoes"
        ordering = ["-data_evento"]

    def __str__(self):
        return self.titulo
