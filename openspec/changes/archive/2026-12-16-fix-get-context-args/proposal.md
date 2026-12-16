# Proposal

## Why

`MetadataMixin.get_context()` accepts only `request` and calls `super().get_context(request)`. Wagtail passes extra positional and keyword arguments to `get_context()`: `Page.serve()` does, and so do `RoutablePageMixin.index_route()` and `RoutablePageMixin.render()`. A routable page that uses the mixin and renders a route with arguments, for example `self.render(request, year=year)`, fails with `TypeError` instead of rendering. When a project class later in the inheritance chain expects those arguments in its own `get_context()`, the mixin drops them on the way.

## What Changes

- A page that uses the mixin accepts the same extra positional and keyword arguments in `get_context()` that Wagtail's `Page.get_context()` accepts.
- The mixin forwards those arguments unchanged to the next class in the inheritance chain.
- The `meta` object is still added to the template context as before.
- `CHANGES.rst` gets an entry in a new `3.1.4 (unreleased)` section.

No other behaviour changes. Nothing breaks for existing users: calls with only `request` work as before.

## Capabilities

### New Capabilities

- `page-context`: how a page that uses the mixin builds its template context, including the `meta` object and its compatibility with Wagtail's page rendering and routable pages.

### Modified Capabilities

None. The existing `structured-data` spec covers only the JSON-LD output.

## Impact

- Code: `src/wagtailmetadata/models.py` (`MetadataMixin.get_context`).
- Tests: `tests/test_models.py`, plus a routable test page model, its migration and template in the `tests` package, and `wagtail.contrib.routable_page` in `tests/settings.py`.
- Docs: `CHANGES.rst`.
- Dependencies: none added; `wagtail.contrib.routable_page` ships with Wagtail.
