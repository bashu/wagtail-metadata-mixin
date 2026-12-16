# Tasks

## 1. Failing tests (red)

- [x] 1.1 In `tests/test_models.py`, replace the part of `test_get_meta_image_with_settings` that expects `build_absolute_uri("image.png")` with a test parametrized over the spec scenarios, each a `pytest.param` with an id: `relative_with_request`, `relative_without_request`, `absolute_path`, `full_url` and `cdn_image_url`. Each case sets `META_DEFAULT_IMAGE` and `META_IMAGE_URL` with the `settings` fixture and gives a request factory (`lambda page: RequestFactory().get(page.url)` or `lambda page: None`), so the test body has no conditions. It calls `page.get_meta_image()` inside `meta.utils.set_request(...)` and compares with the expected full URL (`http://testserver/...` with a request, the site's `root_url` without one). Keep the "no default image gives `None`" check as its own test. Verify: `relative_with_request`, `relative_without_request` and `cdn_image_url` fail on the current code, and `absolute_path`, `full_url` and the `None` check pass.

## 2. Fix (green)

- [x] 2.1 In `MetadataMixin.get_meta_image()` in `src/wagtailmetadata/models.py`, prefix a `META_DEFAULT_IMAGE` that starts with neither `http` nor `/` with `get_setting("IMAGE_URL")` before passing it to `build_absolute_uri()`. Add type annotations and a short docstring. Verify: the tests from group 1 pass and `uv run -m pytest` passes in full.

## 3. Documentation

- [x] 3.1 Add a `3.1.5 (unreleased)` section at the top of `CHANGES.rst` with an entry: a relative `META_DEFAULT_IMAGE` is now resolved against `META_IMAGE_URL` (default `STATIC_URL`), as django-meta documents, instead of against the page URL; sites that relied on the old result should use an absolute path such as `/media/default.png`. Verify: the heading and its underline have the same length as the other sections.

## Workflow follow-up

- Archive the change after review.
