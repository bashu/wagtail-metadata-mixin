# Tasks

## 1. Failing tests (red)

- [x] 1.1 In `tests/test_models.py`, add a test parametrized over "request site has a name" and "request site has an empty name": set the site name (`Example` or empty), set `WAGTAIL_SITE_NAME` to `Fallback` with the `settings` fixture, and call `page.get_meta_site_name()` inside `meta.utils.set_request(RequestFactory().get("/"))`. Expect `Example` and `Fallback`. Verify: the named case passes and the empty case fails on the current code with an assertion error (`''` returned).
- [x] 1.2 Add a test where the site name is empty and `WAGTAIL_SITE_NAME` is removed with `del settings.WAGTAIL_SITE_NAME`: assert that `page.as_meta(None).site_name` is empty and that `{% include "meta/meta.html" %}` rendered with that `meta` has no `og:site_name`. Verify: it fails on the current code because the value is `get_meta_site_name`.
- [x] 1.3 Keep `test_get_meta_site_name_with_settings` as the "no request, empty page site name" scenario. Verify: it still passes on the current code.

## 2. Fix (green)

- [x] 2.1 Rewrite `MetadataMixin.get_meta_site_name()` in `src/wagtailmetadata/models.py` to return the first non-empty value of the request site's name, the page site's name and `getattr(settings, "WAGTAIL_SITE_NAME", "")`, falling back to `""`. Add type annotations and a short docstring. Verify: the tests from group 1 pass and `uv run -m pytest` passes in full.

## 3. Documentation

- [x] 3.1 Add an entry to the `3.1.4 (unreleased)` section of `CHANGES.rst`: an empty Wagtail site name now falls back to `WAGTAIL_SITE_NAME`, and when no name is set `og:site_name` is left out instead of showing `get_meta_site_name`. Verify: the section keeps one heading and the entries render as a list.

## Workflow follow-up

- Archive the change after review.
