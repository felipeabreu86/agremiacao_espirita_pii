import logging

from django.core.cache import cache
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from aepedroii.utils.constants import CACHE_AVISOS_ATIVOS_KEY

from .models import Avisos

logger = logging.getLogger(__name__)


@receiver([post_save, post_delete], sender=Avisos)
def invalidar_cache_avisos(sender, instance, **kwargs):
    """Invalida cache de avisos quando há alterações."""
    cache.delete(CACHE_AVISOS_ATIVOS_KEY)
    logger.info(f"Cache de avisos invalidado: {instance.titulo if instance else 'N/A'}")
