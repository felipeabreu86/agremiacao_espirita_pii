from django.apps import AppConfig


class AvisosConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "aepedroii.apps.avisos"
    verbose_name = "avisos"

    def ready(self):
        import aepedroii.apps.avisos.signals  # noqa: F401
