from django.apps import AppConfig


class WagtailMetadataConfig(AppConfig):
    name = "wagtailmetadata"

    def ready(self) -> None:
        """Register the system checks."""
        from . import checks  # noqa: F401, PLC0415
