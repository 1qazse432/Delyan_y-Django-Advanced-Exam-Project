from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"
    verbose_name = "Accounts and access"

    def ready(self):
        from django.db.models.signals import post_migrate
        from .signals import create_user_profile
        from .permissions import ensure_default_groups

        post_migrate.connect(ensure_default_groups)
