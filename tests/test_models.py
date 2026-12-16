import json
import re
from collections.abc import Callable

from django.contrib.auth import get_user_model
from django.core.exceptions import ImproperlyConfigured
from django.template import engines
from django.test import Client
from django.test import RequestFactory
from django.utils import timezone

import pytest
from meta import utils as meta_utils
from pytest_django.fixtures import Settings
from wagtail.images.models import Image
from wagtail.models import Site

from tests.models import RoutableMetadataPage
from tests.models import SimplePage


def test_published_time(page: SimplePage) -> None:
    assert page.published_time == page.first_published_at

    page.go_live_at = timezone.now()

    assert page.published_time == page.go_live_at


@pytest.mark.parametrize(
    ("read_modified", "format_expected"),
    [
        pytest.param(
            lambda meta: meta.modified_time,
            lambda published_at: published_at,
            id="opengraph",
        ),
        pytest.param(
            lambda meta: json.loads(meta.as_json_ld())["dateModified"],
            lambda published_at: published_at.isoformat(),
            id="json_ld",
        ),
    ],
)
def test_modified_time_ignores_drafts(
    page: SimplePage,
    read_modified: Callable,
    format_expected: Callable,
) -> None:
    page.save_revision().publish()
    page.title = "Draft title"
    page.save_revision()
    live_page = SimplePage.objects.get(pk=page.pk)

    meta = live_page.as_meta(RequestFactory().get("/"))

    assert live_page.latest_revision_created_at != live_page.last_published_at
    assert read_modified(meta) == format_expected(live_page.last_published_at)


def test_modified_time_without_publication_is_left_out(page: SimplePage) -> None:
    template = engines["django"].from_string('{% include "meta/meta.html" %}')

    meta = page.as_meta(RequestFactory().get("/"))
    html = template.render({"meta": meta})

    assert meta.modified_time is None
    assert "article:modified_time" not in html


@pytest.mark.parametrize(
    ("flag", "setting", "default"),
    [
        pytest.param("use_og", "META_USE_OG_PROPERTIES", True, id="og"),
        pytest.param("use_twitter", "META_USE_TWITTER_PROPERTIES", True, id="twitter"),
        pytest.param(
            "use_schemaorg",
            "META_USE_SCHEMAORG_PROPERTIES",
            True,
            id="schemaorg",
        ),
        pytest.param("use_json_ld", "META_USE_JSON_LD_SCHEMA", True, id="json_ld"),
        pytest.param("use_title_tag", "META_USE_TITLE_TAG", False, id="title_tag"),
    ],
)
def test_use_flag_follows_setting(
    page: SimplePage,
    settings: Settings,
    flag: str,
    setting: str,
    default: bool,  # noqa: FBT001
) -> None:
    assert getattr(page, flag) is default

    setattr(settings, setting, not default)

    assert getattr(page, flag) is not default


@pytest.mark.parametrize(
    "method",
    [
        "get_meta_og_title",
        "get_meta_twitter_title",
        "get_meta_schemaorg_title",
        "get_meta_og_description",
        "get_meta_twitter_description",
        "get_meta_schemaorg_description",
    ],
)
def test_specific_title_and_description_fall_back_to_general(
    page: SimplePage,
    method: str,
) -> None:
    # False tells django-meta to use the general title or description instead.
    assert getattr(page, method)() is False


def test_get_meta_title(page: SimplePage) -> None:
    assert page.get_meta_title() == "Simple Page"

    page.seo_title = "Lorem ipsum..."

    assert page.get_meta_title() == "Lorem ipsum..."


def test_get_meta_description(page: SimplePage) -> None:
    assert page.get_meta_description() == ""

    page.search_description = "Lorem ipsum dolor sit amet..."

    assert page.get_meta_description() == "Lorem ipsum dolor sit amet..."


def test_get_meta_keywords(page: SimplePage) -> None:
    assert page.get_meta_keywords() == []


def test_get_meta_url(page: SimplePage) -> None:
    assert page.get_meta_url() == page.build_absolute_uri("/simple-page/")


def test_get_meta_image(page: SimplePage, image: Image) -> None:
    assert page.get_meta_image() is None

    page.search_image = image

    assert page.get_meta_image() == page.build_absolute_uri(
        image.get_rendition("fill-800x450").url,
    )


def test_get_meta_image_without_default_image(page: SimplePage) -> None:
    assert page.get_meta_image() is None


@pytest.mark.parametrize(
    ("default_image", "image_url", "make_request", "expected"),
    [
        pytest.param(
            "img/default.png",
            "/static/",
            lambda page: RequestFactory().get(page.url),
            "http://testserver/static/img/default.png",
            id="relative_with_request",
        ),
        pytest.param(
            "img/default.png",
            "/static/",
            lambda page: None,
            "{root_url}/static/img/default.png",
            id="relative_without_request",
        ),
        pytest.param(
            "/media/default.png",
            "/static/",
            lambda page: RequestFactory().get(page.url),
            "http://testserver/media/default.png",
            id="absolute_path",
        ),
        pytest.param(
            "https://cdn.example.com/default.png",
            "/static/",
            lambda page: RequestFactory().get(page.url),
            "https://cdn.example.com/default.png",
            id="full_url",
        ),
        pytest.param(
            "img/default.png",
            "https://cdn.example.com/static/",
            lambda page: RequestFactory().get(page.url),
            "https://cdn.example.com/static/img/default.png",
            id="cdn_image_url",
        ),
    ],
)
def test_get_meta_image_with_default_image(  # noqa: PLR0913, PLR0917
    page: SimplePage,
    site: Site,
    settings: Settings,
    default_image: str,
    image_url: str,
    make_request: Callable,
    expected: str,
) -> None:
    settings.META_DEFAULT_IMAGE = default_image
    settings.META_IMAGE_URL = image_url

    with meta_utils.set_request(make_request(page)):
        image = page.get_meta_image()

    assert image == expected.format(root_url=site.root_url)


@pytest.mark.parametrize(
    ("method", "dimension"),
    [
        pytest.param("get_meta_image_width", "width", id="width"),
        pytest.param("get_meta_image_height", "height", id="height"),
    ],
)
def test_get_meta_image_size(
    page: SimplePage,
    image: Image,
    method: str,
    dimension: str,
) -> None:
    assert getattr(page, method)() is None

    page.search_image = image

    assert getattr(page, method)() == getattr(
        image.get_rendition("fill-800x450"),
        dimension,
    )


@pytest.mark.parametrize(
    ("method", "attribute", "default", "value"),
    [
        pytest.param(
            "get_meta_object_type",
            "object_type",
            "Article",
            "Website",
            id="object_type",
        ),
        pytest.param("get_meta_og_type", "og_type", "Article", "website", id="og_type"),
        pytest.param(
            "get_meta_schemaorg_type",
            "schemaorg_type",
            "Article",
            "Page",
            id="schemaorg_type",
        ),
        pytest.param(
            "get_meta_custom_namespace",
            "custom_namespace",
            None,
            "website",
            id="custom_namespace",
        ),
    ],
)
def test_class_attribute_overrides_default(
    page: SimplePage,
    method: str,
    attribute: str,
    default: str | None,
    value: str,
) -> None:
    assert getattr(page, method)() == default

    setattr(page, attribute, value)

    assert getattr(page, method)() == value


@pytest.mark.parametrize(
    ("method", "setting", "default", "value"),
    [
        pytest.param(
            "get_meta_twitter_site",
            "META_TWITTER_SITE",
            "",
            "@site",
            id="twitter_site",
        ),
        pytest.param(
            "get_meta_twitter_creator",
            "META_TWITTER_AUTHOR",
            "",
            "@author",
            id="twitter_creator",
        ),
        pytest.param(
            "get_meta_og_app_id",
            "META_FB_APPID",
            "",
            "12345",
            id="og_app_id",
        ),
        pytest.param(
            "get_meta_og_profile_id",
            "META_FB_PROFILE_ID",
            "",
            "profile",
            id="og_profile_id",
        ),
        pytest.param(
            "get_meta_og_publisher",
            "META_FB_PUBLISHER",
            "",
            "https://facebook.com/foo",
            id="og_publisher",
        ),
        pytest.param(
            "get_meta_custom_namespace",
            "META_OG_NAMESPACES",
            None,
            ["foo", "bar"],
            id="custom_namespace",
        ),
        pytest.param("get_meta_locale", "LANGUAGE_CODE", "en-us", "ru_RU", id="locale"),
    ],
)
def test_value_follows_setting(  # noqa: PLR0913, PLR0917
    page: SimplePage,
    settings: Settings,
    method: str,
    setting: str,
    default: str | None,
    value: str | list[str],
) -> None:
    assert getattr(page, method)() == default

    setattr(settings, setting, value)

    assert getattr(page, method)() == value


def test_get_meta_site_name(page: SimplePage, site: Site) -> None:
    assert page.get_meta_site_name() == "Example"

    site.site_name = "Site Name"
    site.save()

    assert page.get_meta_site_name() == "Site Name"


def test_get_meta_site_name_with_settings(
    page: SimplePage,
    site: Site,
    settings: Settings,
) -> None:
    site.site_name = ""
    site.save()
    settings.WAGTAIL_SITE_NAME = "Site Name"

    assert page.get_meta_site_name() == "Site Name"


@pytest.mark.parametrize(
    ("site_name", "expected"),
    [
        pytest.param("Example", "Example", id="request_site_named"),
        pytest.param("", "Fallback", id="request_site_unnamed"),
    ],
)
def test_get_meta_site_name_with_request(
    page: SimplePage,
    site: Site,
    settings: Settings,
    site_name: str,
    expected: str,
) -> None:
    site.site_name = site_name
    site.save()
    settings.WAGTAIL_SITE_NAME = "Fallback"

    with meta_utils.set_request(RequestFactory().get("/")):
        meta_site_name = page.get_meta_site_name()

    assert meta_site_name == expected


def test_site_name_without_any_source_is_left_out(
    page: SimplePage,
    site: Site,
    settings: Settings,
) -> None:
    site.site_name = ""
    site.save()
    del settings.WAGTAIL_SITE_NAME

    template = engines["django"].from_string('{% include "meta/meta.html" %}')

    meta = page.as_meta(None)
    html = template.render({"meta": meta})

    assert meta.site_name == ""
    assert "og:site_name" not in html


def test_get_meta_twitter_type(page: SimplePage, image: Image) -> None:
    assert page.get_meta_twitter_type() == "summary"

    page.search_image = image

    assert page.get_meta_twitter_type() == "summary_large_image"


def test_get_domain(page: SimplePage, site: Site) -> None:
    assert page.get_domain() == "example.com"

    site.hostname = "domain.com"
    site.save()

    assert page.get_domain() == "domain.com"


def test_get_domain_without_site_raises(page: SimplePage, site: Site) -> None:
    site.delete()

    with pytest.raises(ImproperlyConfigured, match="META_SITE_DOMAIN is not set"):
        page.get_domain()


def test_get_domain_without_site_with_settings(
    page: SimplePage,
    site: Site,
    settings: Settings,
) -> None:
    site.delete()
    settings.META_SITE_DOMAIN = "example.org"

    assert page.get_domain() == "example.org"


def test_get_meta_og_author_url(page: SimplePage) -> None:
    assert page.get_meta_og_author_url() == page.get_author_url()


def test_get_author(page: SimplePage) -> None:
    assert page.get_author().get_full_name() is None


def test_get_author_with_owner(page: SimplePage) -> None:
    page.owner = get_user_model().objects.create(
        username="author",
        first_name="Jane",
        last_name="Doe",
    )

    assert page.get_author().get_full_name() == "Jane Doe"


def test_build_absolute_uri_with_absolute_url(page: SimplePage) -> None:
    assert (
        page.build_absolute_uri("http://external.example/")
        == "http://external.example/"
    )


def test_build_absolute_uri_without_site_raises(page: SimplePage, site: Site) -> None:
    site.delete()

    with pytest.raises(NotImplementedError):
        page.build_absolute_uri("/foo/")


def test_get_context(page: SimplePage) -> None:
    request = RequestFactory().get("/")

    context = page.get_context(request)

    meta = context["meta"]
    assert meta.title == page.title
    assert meta.url == page.get_meta_url()
    assert context["page"] is page
    assert context["request"] is request


def test_get_context_passes_route_arguments_on(site: Site, client: Client) -> None:
    page = site.root_page.add_child(
        instance=RoutableMetadataPage(title="Routable Page"),
    )

    response = client.get(f"{page.url}year/2024/")

    assert response.status_code == 200  # noqa: PLR2004
    assert response.context["route_kwargs"] == {"year": 2024}
    assert "meta" in response.context


JSON_LD_PATTERN = re.compile(
    r'<script type="application/ld\+json">(.*?)</script>',
    re.DOTALL,
)

SCRIPT_BREAKOUT = "x</script><script>alert(1)</script> & co"


def extract_json_ld(html: str) -> str:
    """Return the text of the first JSON-LD block in the rendered HTML."""
    return JSON_LD_PATTERN.search(html).group(1)


def render_meta_html(page: SimplePage) -> str:
    """Render the metadata tags of a page the way a project template includes them."""
    request = RequestFactory().get(page.url)
    template = engines["django"].from_string('{% include "meta/meta.html" %}')
    return template.render(page.get_context(request), request)


@pytest.mark.parametrize(
    "set_field",
    [
        pytest.param(lambda page, value: setattr(page, "title", value), id="title"),
        pytest.param(
            lambda page, value: setattr(page, "seo_title", value),
            id="seo_title",
        ),
        pytest.param(
            lambda page, value: setattr(page, "search_description", value),
            id="search_description",
        ),
        pytest.param(
            lambda page, value: setattr(
                page,
                "owner",
                get_user_model().objects.create(username="owner", first_name=value),
            ),
            id="owner_name",
        ),
    ],
)
def test_json_ld_cannot_break_out_of_script(
    page: SimplePage,
    set_field: Callable[[SimplePage, str], None],
) -> None:
    set_field(page, SCRIPT_BREAKOUT)

    html = render_meta_html(page)

    assert html.count("<script") == 1
    assert html.count("</script>") == 1
    assert not set("<>&") & set(extract_json_ld(html))


def test_json_ld_parses_back_to_page_data(page: SimplePage) -> None:
    page.title = "Tom & Jerry <b>live</b>"
    page.search_description = "Cats > dogs & <i>mice</i>"
    page.owner = get_user_model().objects.create(
        username="owner",
        first_name="A&B",
        last_name="<Smith>",
    )

    data = json.loads(extract_json_ld(render_meta_html(page)))

    assert data["name"] == "Tom & Jerry <b>live</b>"
    assert data["headline"] == "Tom & Jerry <b>live</b>"
    assert data["description"] == "Cats > dogs & <i>mice</i>"
    assert data["author"] == "A&B <Smith>"
    assert data["@context"] == "http://schema.org"
    assert data["@type"] == page.get_meta_schemaorg_type()


def test_json_ld_without_special_characters_is_plain_json(page: SimplePage) -> None:
    page.search_description = "Plain description"

    json_ld = extract_json_ld(render_meta_html(page))

    assert json_ld == json.dumps(json.loads(json_ld))
