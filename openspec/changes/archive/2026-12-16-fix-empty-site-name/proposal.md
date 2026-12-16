# Proposal

## Why

The site name in the metadata (`og:site_name`) is wrong in two cases:

- **The request's site has an empty name.** When a page is rendered for a request and the matching Wagtail site has no name, `get_meta_site_name()` returns that empty name. It never falls back to `WAGTAIL_SITE_NAME`, so `og:site_name` disappears from the page.
- **`WAGTAIL_SITE_NAME` is not set.** When there is no request, the site has no name and `WAGTAIL_SITE_NAME` is not set, reading the setting raises `AttributeError`. django-meta treats that error as "this value is a literal", so the page shows `og:site_name` with the text `get_meta_site_name`.

Both cases were reproduced against the current code.

## What Changes

- The site name comes from the first non-empty value of:
  1. the name of the Wagtail site that matches the request;
  2. the name of the page's own site;
  3. `WAGTAIL_SITE_NAME`.
- An empty value at any step is skipped instead of being returned.
- When none of them is set, the site name is empty and `og:site_name` is left out. The method name never appears in a tag.
- `CHANGES.rst` gets an entry in the existing `3.1.4 (unreleased)` section.

Nothing breaks for existing users. Sites that already have a name, or that set `WAGTAIL_SITE_NAME`, see the same output as before.

## Capabilities

### New Capabilities

- `site-identity`: how the metadata names and identifies the site a page belongs to, starting with the site name.

### Modified Capabilities

None. `page-context` covers the template context and `structured-data` covers JSON-LD; neither states where the site name comes from.

## Impact

- Code: `src/wagtailmetadata/models.py` (`MetadataMixin.get_meta_site_name`).
- Tests: `tests/test_models.py`.
- Docs: `CHANGES.rst`.
- Dependencies: none.
