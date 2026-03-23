from django.apps import AppConfig


class LibraryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'app'

    def ready(self):
        # post_migrate signal-ро пайваст мекунем,
        # то role ва permission-ҳо автоматӣ танзим шаванд.
        from . import signals  # noqa: F401
