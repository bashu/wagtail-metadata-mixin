from typing import Any

from django.http import HttpRequest
from django.utils.text import Truncator

from wagtail.admin.panels import FieldPanel
from wagtail.fields import RichTextField
from wagtail.models import Page
from wagtail.rich_text import get_text_for_indexing

from wagtailmetadata.models import MetadataPageMixin


class HomePage(MetadataPageMixin, Page):
    promote_panels = Page.promote_panels + MetadataPageMixin.panels

    def get_context(
        self,
        request: HttpRequest,
        *args: Any,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Add the published articles under this page, newest first."""
        context = super().get_context(request, *args, **kwargs)
        context["articles"] = (
            ArticlePage.objects.live()
            .child_of(self)
            .select_related("search_image")
            .order_by("-first_published_at")
        )
        return context


class ArticlePage(MetadataPageMixin, Page):
    og_type = "article"
    object_type = "article"
    schemaorg_type = "Article"

    body = RichTextField(blank=True)

    content_panels = [*Page.content_panels, FieldPanel("body")]
    promote_panels = Page.promote_panels + MetadataPageMixin.panels

    def get_meta_description(self) -> str:
        return self.search_description or Truncator(
            get_text_for_indexing(self.body),
        ).words(20)
