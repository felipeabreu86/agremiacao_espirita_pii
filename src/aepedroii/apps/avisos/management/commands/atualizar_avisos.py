from django.core.management.base import BaseCommand
from django.utils import timezone

from aepedroii.apps.avisos.models import Avisos


class Command(BaseCommand):
    help = "Atualiza status dos avisos diariamente"

    def handle(self, *args, **kwargs):
        """
        Atualiza o status dos avisos com base na data do evento.
        1. Se a data do evento já passou, marca o aviso como inativo.
        2. Se a data do evento ainda não passou, marca o aviso como ativo.

        Este comando deve ser executado diariamente via cron ou agendador de tarefas.
        """
        agora = timezone.now()

        Avisos.objects.filter(data_evento__lt=agora, is_active=True).update(is_active=False)
        Avisos.objects.filter(data_evento__gte=agora, is_active=False).update(is_active=True)

        self.stdout.write(self.style.SUCCESS("Avisos atualizados com sucesso!"))
