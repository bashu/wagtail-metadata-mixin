# Proposal

## Why

`MetadataMixin.get_meta_image()` passes `META_DEFAULT_IMAGE` to `build_absolute_uri()` unchanged. A relative value such as `img/default.png` therefore resolves against the URL of the page being rendered, or against the site root when there is no request. Neither is where the file lives, so `og:image`, `twitter:image` and the JSON-LD image point to a missing file, and the link previews on social networks have no picture.

Reproduced on the current code with `META_DEFAULT_IMAGE = "img/default.png"`:

- page `/post/` with a request: `http://testserver/post/img/default.png`;
- no request: `http://localhost/img/default.png`;
- where the file is: `/static/img/default.png`.

django-meta itself documents a relative `META_DEFAULT_IMAGE` as relative to `META_IMAGE_URL`, which defaults to `STATIC_URL`, and resolves it that way when it builds the image. The mixin overrides that path and loses the prefix.

## What Changes

- A relative `META_DEFAULT_IMAGE`, one that starts with neither `http` nor `/`, is prefixed with `META_IMAGE_URL` (default `STATIC_URL`) and then made absolute, the same way django-meta does it.
- A value that starts with `/` or `http` is used as before.
- When `META_IMAGE_URL` is itself a full URL, such as a CDN, the image URL points there.
- The existing test that expected the page-relative result is replaced.
- `CHANGES.rst` gets a new `3.1.5 (unreleased)` section with an entry.

**Behaviour change.** A site that used a relative value which happened to work only on the home page (for example `media/default.png`, which gave `/media/default.png` there) now gets `META_IMAGE_URL` in front (`/static/media/default.png`). Such sites should switch to an absolute path (`/media/default.png`). The `CHANGES.rst` entry says so.

## Capabilities

### New Capabilities

- `meta-images`: which image the metadata of a page reports and how its URL is built, starting with the default image.

### Modified Capabilities

None.

## Impact

- Code: `src/wagtailmetadata/models.py` (`MetadataMixin.get_meta_image`).
- Tests: `tests/test_models.py` (`test_get_meta_image_with_settings` replaced).
- Docs: `CHANGES.rst`.
- Dependencies: none.
