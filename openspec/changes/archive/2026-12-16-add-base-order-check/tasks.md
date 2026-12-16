# Tasks

## 1. Failing tests (red)

- [x] 1.1 Add `tests/test_checks.py`. Declare page models without migrations through an `isolated_apps` fixture that wraps `django.test.utils.isolate_apps("tests")` and afterwards restores Wagtail's global `PAGE_MODEL_CLASSES`, which `isolate_apps` does not undo, then run `django.core.checks.run_checks(app_configs=[<isolated registry>.get_app_config("tests")], tags=[Tags.models])` and keep the messages with id `wagtailmetadata.W001`. Tests:
  - `Page` before the mixin: the messages equal, as Django's documentation recommends for testing checks, a list with one `Warning` with the exact message, hint (`class WrongOrderPage(MetadataPageMixin, Page)`), `obj` the model and id `wagtailmetadata.W001`;
  - the mixin before `Page`: no message, parametrized over `plain` (`MetadataPageMixin, Page`) and `with_routable_mixin` (`RoutablePageMixin, MetadataPageMixin, Page`).

  Verify: the first test fails on the current code because no check exists, the second passes.

## 2. Implementation (green)

- [x] 2.1 Add `src/wagtailmetadata/checks.py` with a check function registered with `@register(Tags.models)`. It takes `app_configs` and `**kwargs`, goes through `config.get_models()` of the given configs (or `apps.get_models()` when there are none), and for each model that subclasses both `MetadataMixin` and `wagtail.models.Page` with `Page` before `MetadataMixin` in `__mro__` returns a `Warning` with id `wagtailmetadata.W001`, `obj` the model, and the message and hint the test from 1.1 expects, both naming the model. Annotate it and add a short docstring.
- [x] 2.2 Add `src/wagtailmetadata/apps.py` with an `AppConfig` for `wagtailmetadata` whose `ready()` imports `checks`, so the check is registered when the app is installed. Verify: the tests from group 1 pass, `uv run -m pytest` passes in full, and `manage.py check` with `DJANGO_SETTINGS_MODULE=tests.settings` reports no issues.

## 3. Documentation

- [x] 3.1 In `README.rst`, after the first `MetadataPageMixin, Page` example, add a short note: the mixin must come before `Page` in the base classes, otherwise the metadata does not reach the template; `manage.py check` warns about it with `wagtailmetadata.W001`.
- [x] 3.2 Add an entry to the `3.1.5 (unreleased)` section of `CHANGES.rst`: a new system check, `wagtailmetadata.W001`, warns when a page model lists `Page` before the mixin. Verify: the section keeps one heading and the entries render as a list.

## Workflow follow-up

- Archive the change after review.
