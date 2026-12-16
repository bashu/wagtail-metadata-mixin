from collections.abc import Iterable
from typing import Any

from django.apps import AppConfig
from django.apps import apps
from django.core.checks import CheckMessage
from django.core.checks import Tags
from django.core.checks import Warning as CheckWarning
from django.core.checks import register

from wagtail.models import Page

from .models import MetadataMixin


@register(Tags.models)
def check_base_class_order(
    app_configs: Iterable[AppConfig] | None = None,
    **kwargs: Any,
) -> list[CheckMessage]:
    """Warn about page models whose base class order keeps the metadata out.

    Wagtail's Page.get_context() does not call super(), so when Page comes first
    the mixin never adds the metadata to the template context.
    """

    if app_configs is None:
        candidates = apps.get_models()
    else:
        candidates = [model for config in app_configs for model in config.get_models()]

    return [
        CheckWarning(
            f"{model.__name__} lists Page before the metadata mixin, "
            "so its template gets no metadata.",
            hint=(
                f"Put the mixin first: class {model.__name__}(MetadataPageMixin, Page)."
            ),
            obj=model,
            id="wagtailmetadata.W001",
        )
        for model in candidates
        if issubclass(model, MetadataMixin)
        and issubclass(model, Page)
        and model.__mro__.index(Page) < model.__mro__.index(MetadataMixin)
    ]
