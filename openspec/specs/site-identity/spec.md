# site-identity Specification

## Purpose

Describes how the metadata of a page that uses the mixin names and identifies the site the page belongs to, so that tags such as `og:site_name` always carry a meaningful value or are left out.

## Requirements

### Requirement: Site name falls back through configured sources
The site name in a page's metadata SHALL be the first non-empty value of: the name of the Wagtail site that matches the current request, the name of the page's own site, and the `WAGTAIL_SITE_NAME` setting. An empty value SHALL be skipped.

#### Scenario: Request site has a name
- **GIVEN** the Wagtail site that matches the request is named `Example`
- **WHEN** the page's metadata is built for that request
- **THEN** the site name is `Example`

#### Scenario: Request site has an empty name
- **GIVEN** the Wagtail site that matches the request has an empty name
- **AND** `WAGTAIL_SITE_NAME` is `Fallback`
- **WHEN** the page's metadata is built for that request
- **THEN** the site name is `Fallback`

#### Scenario: No request and the page's site has an empty name
- **GIVEN** there is no current request
- **AND** the page's site has an empty name and `WAGTAIL_SITE_NAME` is `Fallback`
- **WHEN** the page's metadata is built
- **THEN** the site name is `Fallback`

### Requirement: Missing site name is left out
When no source provides a site name, the site name SHALL be empty, and the rendered metadata SHALL NOT contain an `og:site_name` tag. Internal names, such as the name of the method that computes the value, SHALL NOT appear in its place.

#### Scenario: No site name and no setting
- **GIVEN** the page's site has an empty name and `WAGTAIL_SITE_NAME` is not set
- **WHEN** the page's metadata is built without a request
- **THEN** the site name is empty
- **AND** the rendered metadata contains no `og:site_name` tag
