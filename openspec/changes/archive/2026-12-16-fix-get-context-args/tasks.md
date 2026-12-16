# Tasks

## 1. Failing test (red)

- [x] 1.1 Add `wagtail.contrib.routable_page` to `INSTALLED_APPS` in `tests/settings.py`. Verify: `uv run -m pytest` still passes.
- [x] 1.2 In `tests/models.py`, add a small test mixin whose `get_context(request, *args, **kwargs)` calls `super()` and stores the keyword arguments it received in the context as `route_kwargs`, and a page model `RoutableMetadataPage(RoutablePageMixin, MetadataPageMixin, <test mixin>, Page)` with a route `year/<int:year>/` that returns `self.render(request, year=year)`. Generate its migration with `makemigrations tests` and add a minimal template at `tests/templates/tests/routable_metadata_page.html`. Verify: `makemigrations --check` reports no changes and the existing tests pass.
- [x] 1.3 In `tests/test_models.py`, add a test that creates the routable page under the default site's root page, requests `<page url>year/2024/` with the test client and asserts the response status is 200, `response.context["route_kwargs"] == {"year": 2024}` and `"meta"` is in the context. Verify: it fails on the current code with `TypeError` from `get_context()`, the bug itself.
- [x] 1.4 Extend `test_get_context` to also assert that the context contains the `page` and `request` values Wagtail provides, covering the "no extra arguments" scenario. Verify: it passes on the current code.

## 2. Fix (green)

- [x] 2.1 Change `MetadataMixin.get_context()` in `src/wagtailmetadata/models.py` to accept `request, *args, **kwargs` with type annotations and pass them to `super().get_context()`. Verify: the test from 1.3 passes and `uv run -m pytest` passes in full.

## 3. Documentation

- [x] 3.1 Add a `3.1.4 (unreleased)` section to `CHANGES.rst` with an entry: `get_context()` now accepts and passes on the extra arguments Wagtail gives it, which fixes `TypeError` on routable page routes that render with arguments. Verify: the heading and its underline have the same length as the other sections.

## Workflow follow-up

- Archive the change after review.
