# Proposal

## Why

Pages that use `MetadataPageMixin` with `META_USE_JSON_LD_SCHEMA = True` are open to stored XSS. django-meta's `meta/meta.html` renders `<script type="application/ld+json">{{ meta.as_json_ld }}</script>` with autoescaping off. `Meta.as_json_ld()` is plain `json.dumps`, which leaves `<`, `>` and `&` as they are. The mixin fills the JSON-LD schema with values that editors control: the title or SEO title, the search description and the page owner's full name. A title such as `x</script><script>alert(1)</script>` closes the script element, and the injected script runs for every visitor and in the admin preview. Rendering the template confirmed this.

## What Changes

- The JSON-LD that the mixin produces escapes `<`, `>` and `&` as `\u003C`, `\u003E` and `\u0026`, as Django's `json_script` does. Data from a page can no longer end the script element or open a new tag.
- The JSON-LD stays valid JSON, and parsing it gives back the original values, so search engines read the same data as before.
- Projects keep rendering the tags with `{% include "meta/meta.html" %}`. Templates and settings stay the same.
- The rest of django-meta's behaviour stays the same, and the fix does not patch django-meta globally. Views and models that use django-meta without this mixin are not covered.
- `CHANGES.rst` gets a security entry.

Out of scope: fixing django-meta itself (worth reporting upstream separately) and other known quirks of the metadata output.

## Capabilities

### New Capabilities

- `structured-data`: how a page using the mixin exposes Schema.org data as JSON-LD, including the guarantee that it is safe to embed in HTML.

### Modified Capabilities

None. There are no specs in `openspec/specs/` yet.

## Impact

- Code: `src/wagtailmetadata/models.py` (`MetadataMixin` and the object returned by `as_meta()`).
- Tests: `tests/test_models.py`.
- Docs: `CHANGES.rst`.
- Dependencies: none added; `django-meta>=2.5.0` stays.
- Compatibility: the JSON-LD bytes change only where the data contains `<`, `>` or `&`, and the parsed values are the same. Nothing breaks for users.
