from typing import Any

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ImproperlyConfigured
from django.db import models
from django.http import HttpRequest
from django.utils.translation import gettext_lazy as _

from meta import utils
from meta.models import ModelMeta
from meta.settings import get_setting
from meta.views import Meta
from wagtail.admin.panels import FieldPanel
from wagtail.images import get_image_model_string
from wagtail.models import Site

# JSON-LD is printed inside a <script> element without HTML escaping, so these
# characters are written as JSON Unicode escapes, as Django's json_script does.
JSON_SCRIPT_ESCAPES = {ord(char): f"\\u{ord(char):04X}" for char in "<>&"}


class HtmlSafeMeta(Meta):
    """django-meta's Meta whose JSON-LD is safe to embed in a <script> element."""

    def as_json_ld(self) -> str:
        """Return the JSON-LD with <, > and & escaped for use inside HTML."""
        return super().as_json_ld().translate(JSON_SCRIPT_ESCAPES)


class MetadataMixin(ModelMeta):
    context_meta_name = "meta"

    og_type = None
    object_type = None
    schemaorg_type = None
    custom_namespace = None

    _metadata_default = {
        "use_og": "use_og",
        "use_twitter": "use_twitter",
        "use_schemaorg": "use_schemaorg",
        "use_json_ld": "use_json_ld",
        "use_title_tag": "use_title_tag",
        "title": "get_meta_title",
        "og_title": "get_meta_og_title",
        "twitter_title": "get_meta_twitter_title",
        "schemaorg_title": "get_meta_schemaorg_title",
        "description": "get_meta_description",
        "og_description": "get_meta_og_description",
        "twitter_description": "get_meta_twitter_description",
        "schemaorg_description": "get_meta_schemaorg_description",
        "keywords": "get_meta_keywords",
        "url": "get_meta_url",
        "image": "get_meta_image",
        "image_width": "get_meta_image_width",
        "image_height": "get_meta_image_height",
        "object_type": "get_meta_object_type",
        "site_name": "get_meta_site_name",
        "og_type": "get_meta_og_type",
        "og_app_id": "get_meta_og_app_id",
        "og_profile_id": "get_meta_og_profile_id",
        "og_publisher": "get_meta_og_publisher",
        "og_author_url": "get_meta_og_author_url",
        "fb_pages": get_setting("FB_PAGES"),
        "twitter_site": "get_meta_twitter_site",
        "twitter_creator": "get_meta_twitter_creator",
        "twitter_type": "get_meta_twitter_type",
        "schemaorg_type": "get_meta_schemaorg_type",
        "locale": "get_meta_locale",
        "custom_namespace": "get_meta_custom_namespace",
        "get_domain": "get_domain",
    }

    @property
    def use_og(self):
        return get_setting("USE_OG_PROPERTIES")

    @property
    def use_twitter(self):
        return get_setting("USE_TWITTER_PROPERTIES")

    @property
    def use_schemaorg(self):
        return get_setting("USE_SCHEMAORG_PROPERTIES")

    @property
    def use_json_ld(self):
        return get_setting("USE_JSON_LD_SCHEMA")

    @property
    def use_title_tag(self):
        return get_setting("USE_TITLE_TAG")

    def get_meta_title(self):
        return False

    def get_meta_og_title(self):
        return False

    def get_meta_twitter_title(self):
        return False

    def get_meta_schemaorg_title(self):
        return False

    def get_meta_description(self):
        return False

    def get_meta_og_description(self):
        return False

    def get_meta_twitter_description(self):
        return False

    def get_meta_schemaorg_description(self):
        return False

    def get_meta_keywords(self):
        return []

    def get_meta_url(self):
        return False

    def get_meta_image(self) -> str | None:
        """Return the absolute URL of META_DEFAULT_IMAGE, or None when it is unset."""
        default_image = get_setting("DEFAULT_IMAGE")

        if not default_image:
            return None

        # As in django-meta, a relative value is relative to META_IMAGE_URL,
        # not to the page being rendered.
        if not default_image.startswith(("http", "/")):
            default_image = get_setting("IMAGE_URL") + default_image

        return self.build_absolute_uri(default_image)

    def get_meta_image_width(self):
        return None

    def get_meta_image_height(self):
        return None

    def get_meta_object_type(self):
        return self.object_type or get_setting("DEFAULT_TYPE")

    def get_meta_schemaorg_type(self):
        return self.schemaorg_type or get_setting("SCHEMAORG_TYPE")

    def get_meta_site_name(self) -> str:
        """Return the first non-empty site name: request site, page site, setting."""
        request = utils.get_request()

        if request:
            site = Site.find_for_request(request)

            if isinstance(site, Site) and site.site_name:
                return site.site_name

        if hasattr(self, "get_site"):
            site = self.get_site()

            if isinstance(site, Site) and site.site_name:
                return site.site_name

        # An unset setting must not raise: django-meta would take the error as a
        # sign that the value is a literal and print the method name instead.
        return getattr(settings, "WAGTAIL_SITE_NAME", "") or ""

    def get_meta_og_type(self):
        return self.og_type or get_setting("FB_TYPE")

    def get_meta_og_app_id(self):
        return get_setting("FB_APPID")

    def get_meta_og_profile_id(self):
        return get_setting("FB_PROFILE_ID")

    def get_meta_og_publisher(self):
        return get_setting("FB_PUBLISHER")

    def get_meta_og_author_url(self):
        return self.get_author_url()

    def get_meta_twitter_site(self):
        return get_setting("TWITTER_SITE")

    def get_meta_twitter_creator(self):
        return self.get_author_twitter()

    def get_meta_twitter_type(self):
        if self.get_meta_image() is not None:
            return "summary_large_image"
        return "summary"

    def get_meta_locale(self):
        return getattr(settings, "LANGUAGE_CODE", "en_US")

    def get_meta_custom_namespace(self):
        return self.custom_namespace or get_setting("OG_NAMESPACES")

    def get_domain(self):
        request = utils.get_request()
        if request:
            site = Site.find_for_request(request)
            if isinstance(site, Site):
                return site.hostname

        if hasattr(self, "get_site"):
            site = self.get_site()
            if isinstance(site, Site):
                if bool(site.hostname) is True:
                    return site.hostname

        if not get_setting("SITE_DOMAIN"):
            msg = "META_SITE_DOMAIN is not set"
            raise ImproperlyConfigured(msg)

        return get_setting("SITE_DOMAIN")

    def get_author(self):
        class Author:
            fb_url = get_setting("FB_AUTHOR_URL")
            twitter_profile = get_setting("TWITTER_AUTHOR")
            schemaorg_profile = None

            def get_full_name(self):  # pragma: no cover
                return None

        return Author()

    def build_absolute_uri(self, url):
        request = utils.get_request()
        if request is not None:
            return request.build_absolute_uri(url)

        if url.startswith("http"):
            return url

        if hasattr(self, "get_site"):
            site = self.get_site()
            if site is not None:
                return "{}{}".format(
                    site.root_url,
                    url if url.startswith("/") else "/" + url,
                )

        raise NotImplementedError

    def as_meta(self, request: HttpRequest | None = None) -> HtmlSafeMeta:
        """Build the metadata for templates, with HTML-safe JSON-LD."""
        meta = super().as_meta(request)

        # django-meta builds the Meta object itself and offers no way to choose
        # its class. HtmlSafeMeta adds no state, so switching the class keeps
        # everything else as it is.
        meta.__class__ = HtmlSafeMeta
        return meta

    def get_context(
        self,
        request: HttpRequest,
        *args: Any,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Add the metadata object to the template context."""
        context = super().get_context(request, *args, **kwargs)
        context[self.context_meta_name] = self.as_meta(request)
        return context


class MetadataPageMixin(MetadataMixin, models.Model):
    search_image = models.ForeignKey(
        get_image_model_string(),
        verbose_name=_("search image"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    panels = [FieldPanel("search_image")]

    _metadata = {
        "published_time": "published_time",
        "modified_time": "last_published_at",
        "expiration_time": "expire_at",
    }

    _schema = {
        "name": "get_meta_title",
        "headline": "get_meta_title",
        "description": "get_meta_description",
        "image": "get_meta_image",
        "url": "get_meta_url",
        "author": "get_author_name",
        "datePublished": "published_time",
        "dateModified": "last_published_at",
    }

    class Meta:
        abstract = True

    @property
    def published_time(self):
        return self.go_live_at or self.first_published_at

    def get_meta_title(self):
        return self.seo_title or self.title

    def get_meta_description(self):
        return self.search_description

    def get_meta_keywords(self):
        return []

    def get_meta_url(self):
        return self.build_absolute_uri(self.url)

    def get_meta_image(self):
        if self.search_image is not None:
            return self.build_absolute_uri(
                self.search_image.get_rendition(
                    getattr(
                        settings,
                        "WAGTAILMETADATA_SEARCH_IMAGE_RENDITION",
                        "fill-800x450",
                    ),
                ).url,
            )
        return super().get_meta_image()

    def get_meta_image_width(self):
        if self.search_image is not None:
            rendition = self.search_image.get_rendition(
                getattr(
                    settings,
                    "WAGTAILMETADATA_SEARCH_IMAGE_RENDITION",
                    "fill-800x450",
                ),
            )
            return rendition.width
        return super().get_meta_image_width()

    def get_meta_image_height(self):
        if self.search_image is not None:
            rendition = self.search_image.get_rendition(
                getattr(
                    settings,
                    "WAGTAILMETADATA_SEARCH_IMAGE_RENDITION",
                    "fill-800x450",
                ),
            )
            return rendition.height
        return super().get_meta_image_height()

    def get_author(self):
        author = super().get_author()
        if hasattr(self, "owner") and isinstance(self.owner, get_user_model()):
            author.get_full_name = self.owner.get_full_name
        return author
