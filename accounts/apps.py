from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):
        # Registra a sincronização de grupo e acesso ao Admin.
        from . import signals  # noqa: F401
