from typing import Any

from django.http import HttpRequest
from django.template.response import TemplateResponse

from wagtail.contrib.routable_page.models import RoutablePageMixin
from wagtail.contrib.routable_page.models import path
from wagtail.models import Page

from wagtailmetadata.models import MetadataPageMixin


class SimplePage(MetadataPageMixin, Page):
    promote_panels = Page.promote_panels + MetadataPageMixin.panels


class RouteKwargsContextMixin:
    """Put the keyword arguments that reach get_context() into the context."""

    def get_context(
        self,
        request: HttpRequest,
        *args: Any,
        **kwargs: Any,
    ) -> dict[str, Any]:
        context = super().get_context(request, *args, **kwargs)
        context["route_kwargs"] = kwargs
        return context


class RoutableMetadataPage(
    RoutablePageMixin,
    MetadataPageMixin,
    RouteKwargsContextMixin,
    Page,
):
    @path("year/<int:year>/")
    def by_year(self, request: HttpRequest, year: int) -> TemplateResponse:
        return self.render(request, year=year)
