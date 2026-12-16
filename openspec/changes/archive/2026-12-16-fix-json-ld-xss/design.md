# Design

## Context

The JSON-LD block comes from django-meta in three steps:

1. `ModelMeta.as_meta()` builds a `meta.views.Meta` object. It imports the class directly and offers no hook to replace it; only django-meta's view mixin has `meta_class`, and the model mixin does not.
2. `meta/meta.html` prints `{{ meta.as_json_ld }}` inside `{% autoescape off %}`.
3. `Meta.as_json_ld()` returns `json.dumps(schema)`, and the output is not escaped for HTML.

`MetadataMixin.get_context()` in `src/wagtailmetadata/models.py` puts `self.as_meta(request)` into the template context. Every page that uses the mixin therefore gets its `Meta` object from `as_meta()`, which makes it the single place to control what the template receives.

See `proposal.md` for the motivation and `specs/structured-data/spec.md` for the required behaviour.

## Goals / Non-Goals

**Goals:**
- Escape the JSON-LD at the one point where it becomes text, for every page that uses the mixin.
- Rely only on django-meta's public behaviour (`as_meta()`, `Meta.as_json_ld()`), so future django-meta releases are less likely to break the fix.

**Non-Goals:**
- Escaping or cleaning the schema data itself. The values stay as the editor wrote them, and only their JSON text form changes.
- Protecting `Meta` objects built outside the mixin, for example by django-meta's own view mixin.

## Decisions

### Escape when serializing, not in the data

`as_json_ld()` output gets `<`, `>` and `&` replaced with `\u003C`, `\u003E` and `\u0026`. Inside a JSON string these are equivalent escapes, and outside strings JSON never uses these characters, so the result is valid JSON that parses to the same values.

Alternatives considered:
- **Escape the values in `get_meta_*` or in `_schema`.** Rejected: this changes the data that search engines see, and a value missed by a future field would be unsafe again.
- **Override `meta/meta.html` in this app's templates.** Rejected: whether it applies depends on the order of `INSTALLED_APPS`, and the copy would drift from django-meta's template.
- **Use the `json_script` template filter.** Rejected: it renders its own `<script>` element with an `id`, which does not fit the existing template.

### A `Meta` subclass, applied in `MetadataMixin.as_meta()`

Add a small subclass of `meta.views.Meta` that overrides only `as_json_ld()`: it calls the parent method and escapes its result with `str.translate`. `MetadataMixin.as_meta()` calls `super().as_meta(request)` and switches the returned object's class to this subclass. The subclass adds no state, so switching the class is safe, and everything else about the object stays the same.

Alternatives considered:
- **Copy the body of `ModelMeta.as_meta()` and construct the subclass directly.** Rejected: it duplicates django-meta code that would silently drift.
- **Monkeypatch `meta.views.Meta.as_json_ld` globally.** Rejected: a library must not change another library's behaviour for the whole project.
- **Wrap the `Meta` object in a proxy.** Rejected: it is more code for the same result, and it breaks `isinstance(meta, Meta)` checks.

### Own escape table

Define the three-character translation table in `wagtailmetadata` instead of importing `django.utils.html._json_script_escapes`, which is private and may change.

### Tests

The tests render `{% include "meta/meta.html" %}` with the context from `page.get_context(request)`, so they cover the template path users rely on. They use pytest functions in `tests/test_models.py`. The editor-controlled fields are listed with `pytest.mark.parametrize` so that one test covers title, SEO title, search description and owner name.

## Risks / Trade-offs

- [A future django-meta release changes `as_meta()` to return another type, or gives `Meta` `__slots__` or required state] → The tests render the real template and fail if escaping stops working. The subclass has no state of its own.
- [django-meta fixes the bug itself and escapes too] → Escaping twice is not possible: after the first pass the text has no `<`, `>` or `&` left to replace, so the output stays correct. The subclass can then be removed.
- [Code that calls `as_json_ld()` and expects raw characters] → The parsed JSON is the same. Only byte-for-byte comparisons of data that contains these characters see a difference.

## Migration Plan

No migration is needed. This is a patch release with no setting or template changes. Rolling back means reverting the release.
