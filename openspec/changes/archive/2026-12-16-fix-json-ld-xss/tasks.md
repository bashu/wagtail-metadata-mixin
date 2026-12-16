# Tasks

## 1. Failing tests (red)

- [x] 1.1 In `tests/test_models.py`, add a pytest fixture or helper that renders `{% include "meta/meta.html" %}` with the context from `page.get_context(request)`, and a helper that extracts the JSON-LD block from the HTML. Verify: the module still imports and the existing tests pass with `uv run -m pytest tests/test_models.py`.
- [x] 1.2 Add a test, parametrized over title, SEO title, search description and owner full name, that sets the field to a value containing `</script><script>alert(1)</script>` and `&`. It asserts that the HTML has exactly one `<script` and one `</script>`, and that the JSON-LD block contains no raw `<`, `>` or `&`. Verify: every case fails on the current code with an assertion error, not an error in the test setup.
- [x] 1.3 Add a test that parses the JSON-LD block of such a page and checks that `name`, `headline`, `description` and `author` equal the original strings, `@context` is `http://schema.org` and `@type` is the page's Schema.org type. Verify: it passes on the current code, which parses correctly but is unsafe, and keeps passing after the fix.
- [x] 1.4 Add a test that a page with plain values produces JSON-LD with no `\u003C`, `\u003E` or `\u0026` sequences, so ordinary output stays unchanged. Verify: it passes on the current code.

## 2. Fix (green)

- [x] 2.1 In `src/wagtailmetadata/models.py`, add a constant translation table for `<`, `>` and `&` and a subclass of `meta.views.Meta` that overrides only `as_json_ld()` to escape the parent's output. Use type annotations and a short docstring. Verify: the module imports and the existing tests still pass.
- [x] 2.2 Override `MetadataMixin.as_meta()` to call `super().as_meta(request)` and switch the returned object's class to the subclass, with a short comment on why the class is switched instead of building the object directly. Verify: all tests from group 1 pass, and the full suite passes with `uv run -m pytest`.
- [x] 2.3 Check the example by rendering an article titled `x</script><script>alert(1)</script>` on a temporary database. Verify: the response has a single JSON-LD `</script>` and contains `\u003C/script\u003E`.

## 3. Documentation

- [x] 3.1 Add a `3.1.3 (unreleased)` section to `CHANGES.rst`, since 3.1.2 is already tagged, with a security entry: JSON-LD is now escaped for HTML, which fixes stored XSS through page titles, descriptions and owner names when `META_USE_JSON_LD_SCHEMA` is on. Verify: the section heading and underline lengths match the existing ones.

## Workflow follow-up

- Report the unescaped `as_json_ld()` to django-meta privately (a security advisory, not a public issue) once the fix is released.
- Archive the change after review.
