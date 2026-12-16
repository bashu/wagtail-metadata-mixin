# meta-images Specification

## Purpose

Describes which image the metadata of a page that uses the mixin reports and how its URL is built, so that `og:image`, `twitter:image` and the JSON-LD image point to a file that exists.

## Requirements

### Requirement: Relative default image is resolved against the image URL setting
When a page has no image of its own, a `META_DEFAULT_IMAGE` that starts with neither `http` nor `/` SHALL be prefixed with `META_IMAGE_URL`, which defaults to `STATIC_URL`, as django-meta does. Values that start with `/` or `http` SHALL NOT be prefixed.

#### Scenario: Relative value on a nested page with a request
- **GIVEN** `META_DEFAULT_IMAGE` is `img/default.png` and `META_IMAGE_URL` is `/static/`
- **WHEN** the image URL of the page `/post/` is built for a request to that page
- **THEN** the URL is `/static/img/default.png` on the request's host

#### Scenario: Image URL setting is a full URL
- **GIVEN** `META_DEFAULT_IMAGE` is `img/default.png` and `META_IMAGE_URL` is `https://cdn.example.com/static/`
- **WHEN** the image URL is built for a request
- **THEN** the URL is `https://cdn.example.com/static/img/default.png`

#### Scenario: Absolute path
- **GIVEN** `META_DEFAULT_IMAGE` is `/media/default.png`
- **WHEN** the image URL is built for a request
- **THEN** the URL is `/media/default.png` on the request's host

#### Scenario: No default image
- **GIVEN** the page has no image and `META_DEFAULT_IMAGE` is empty
- **WHEN** the image URL is built
- **THEN** there is no image

### Requirement: Default image URL is absolute
The default image URL SHALL be absolute: built with the scheme and host of the current request, or with the root URL of the page's site when there is no request. A full URL SHALL be used unchanged. The URL SHALL NOT depend on the path of the page being rendered.

#### Scenario: Relative value without a request
- **GIVEN** `META_DEFAULT_IMAGE` is `img/default.png` and `META_IMAGE_URL` is `/static/`
- **WHEN** the image URL is built without a request
- **THEN** the URL is `/static/img/default.png` on the root URL of the page's site

#### Scenario: Full URL
- **GIVEN** `META_DEFAULT_IMAGE` is `https://cdn.example.com/default.png`
- **WHEN** the image URL is built
- **THEN** the URL is `https://cdn.example.com/default.png`
