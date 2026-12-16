# Proposal

## Why

`MetadataPageMixin` adds the metadata object to the template context in `get_context()`. When a page model lists Wagtail's `Page` before the mixin, as in `class MyPage(Page, MetadataPageMixin)`, Wagtail's own `get_context()` comes first in the method resolution order. It does not call `super()`, so the mixin's `get_context()` never runs. The template gets no `meta`, the page renders without any meta tags, and nothing reports the problem.

Confirmed on the current code: with that order `get_context` resolves to Wagtail's `AbstractPage`; `Page` is at position 1 of the MRO and `MetadataMixin` at position 17. With `class MyPage(MetadataPageMixin, Page)` the mixin comes first.

## What Changes

- A Django system check, `wagtailmetadata.W001`, warns about every installed page model that uses the mixin but has `Page` before it in its bases. The warning names the model and tells how to fix the order.
- It is a warning, not an error, so `runserver`, `migrate` and deployments that run today keep running.
- The package gets an `apps.py` with an app config that registers the check, and a `checks.py` with the check itself.
- The check runs only when `wagtailmetadata` is in `INSTALLED_APPS`, as the README already asks.
- README gets a short note on the base class order and the warning. `CHANGES.rst` gets an entry in the `3.1.5 (unreleased)` section.

Nothing breaks for existing users. Projects with the wrong order see a new warning in `manage.py check`; their pages render as before until they fix the order.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `page-context`: adds a requirement that a page model whose base classes stop the metadata from reaching the template is reported by a system check.

## Impact

- Code: new `src/wagtailmetadata/apps.py` and `src/wagtailmetadata/checks.py`.
- Tests: new `tests/test_checks.py`.
- Docs: `README.rst`, `CHANGES.rst`.
- Dependencies: none.
- Versioning: a new check is a small feature rather than a fix, so the next release may be 3.2.0 instead of 3.1.5. The release decides that.
