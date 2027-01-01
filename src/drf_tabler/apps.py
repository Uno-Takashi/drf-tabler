from django.apps import AppConfig


class DRFTablerConfig(AppConfig):
    name = "drf_tabler"
    verbose_name = "REST framework in Tabler"

    def ready(self) -> None:
        from . import checks  # noqa: F401
