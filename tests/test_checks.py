from collections.abc import Iterator

from django.apps import AppConfig
from django.apps.registry import Apps
from django.core.checks import CheckMessage
from django.core.checks import Tags
from django.core.checks import Warning as CheckWarning
from django.core.checks import run_checks
from django.test.utils import isolate_apps

import pytest
from wagtail.contrib.routable_page.models import RoutablePageMixin
from wagtail.models import PAGE_MODEL_CLASSES
from wagtail.models import Page

from wagtailmetadata.models import MetadataPageMixin


@pytest.fixture
def isolated_apps() -> Iterator[Apps]:
    """Give an app registry for throwaway models and forget their page types after."""
    page_models = PAGE_MODEL_CLASSES.copy()

    with isolate_apps("tests") as registry:
        yield registry

    # Wagtail adds every page class to a global list when the class is created,
    # and isolate_apps does not undo that.
    PAGE_MODEL_CLASSES[:] = page_models


def find_order_warnings(app_config: AppConfig) -> list[CheckMessage]:
    """Run the model checks for one app and keep the base class order warnings."""
    messages = run_checks(app_configs=[app_config], tags=[Tags.models])
    return [message for message in messages if message.id == "wagtailmetadata.W001"]


def test_page_before_mixin_is_reported(isolated_apps: Apps) -> None:
    class WrongOrderPage(Page, MetadataPageMixin):
        pass

    warnings = find_order_warnings(isolated_apps.get_app_config("tests"))

    assert warnings == [
        CheckWarning(
            "WrongOrderPage lists Page before the metadata mixin, "
            "so its template gets no metadata.",
            hint="Put the mixin first: class WrongOrderPage(MetadataPageMixin, Page).",
            obj=WrongOrderPage,
            id="wagtailmetadata.W001",
        ),
    ]


@pytest.mark.parametrize(
    "bases",
    [
        pytest.param((MetadataPageMixin, Page), id="plain"),
        pytest.param(
            (RoutablePageMixin, MetadataPageMixin, Page),
            id="with_routable_mixin",
        ),
    ],
)
def test_mixin_before_page_is_not_reported(
    isolated_apps: Apps,
    bases: tuple[type, ...],
) -> None:
    type("RightOrderPage", bases, {"__module__": __name__})

    warnings = find_order_warnings(isolated_apps.get_app_config("tests"))

    assert warnings == []
