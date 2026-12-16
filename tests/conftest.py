from collections.abc import Iterator
from pathlib import Path

import pytest
from meta import utils as meta_utils
from pytest_django.fixtures import Settings
from wagtail.images.models import Image
from wagtail.images.tests.utils import get_test_image_file
from wagtail.models import Site

from tests.models import SimplePage


@pytest.fixture(autouse=True)
def media_root(settings: Settings, tmp_path: Path) -> Path:
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


@pytest.fixture(autouse=True)
def meta_request_cleanup() -> Iterator[None]:
    """Forget the request django-meta keeps in a thread-local after rendering."""
    yield

    # `meta.utils.set_request()` stores the request and never restores the
    # previous value, so without this one test's request leaks into the next.
    with meta_utils.set_request(None):
        pass


@pytest.fixture
def site(db: None) -> Site:
    site = Site.objects.get(is_default_site=True)
    site.site_name = "Example"
    site.hostname = "example.com"
    site.save()
    return site


@pytest.fixture
def page(site: Site) -> SimplePage:
    return site.root_page.add_child(instance=SimplePage(title="Simple Page"))


@pytest.fixture
def image(db: None) -> Image:
    return Image.objects.create(title="Image", file=get_test_image_file())
