# page-context Specification

## Purpose

Describes how a Wagtail page that uses the metadata mixin builds its template context: which metadata it adds and how it stays compatible with the way Wagtail and routable pages render a page.

## Requirements

### Requirement: Template context includes the metadata object
When a page that uses the mixin builds its template context, the context SHALL contain the page's metadata object under the mixin's context name (`meta` by default), alongside the values Wagtail itself provides.

#### Scenario: Page served without extra arguments
- **WHEN** a page that uses the mixin builds its template context for a request with no extra arguments
- **THEN** the context contains `meta` with the page's title and absolute URL
- **AND** the context contains the `page` and `request` values that Wagtail provides

### Requirement: Extra context arguments are accepted and passed on
A page that uses the mixin SHALL accept the extra positional and keyword arguments that Wagtail passes when building a page's template context, and SHALL pass them unchanged to the rest of the page's class hierarchy.

#### Scenario: Routable page route renders with arguments
- **GIVEN** a routable page that uses the mixin and has a route `year/<int:year>/` that renders the page with `year` as a keyword argument
- **WHEN** the route `year/2024/` is requested
- **THEN** the response renders successfully instead of failing
- **AND** the template context contains `meta`

#### Scenario: Arguments reach classes later in the hierarchy
- **GIVEN** a page class whose hierarchy has, after the mixin, a class that reads the keyword arguments it receives when building the context
- **WHEN** the page builds its context with the keyword argument `year=2024`
- **THEN** that class receives `year=2024` unchanged

### Requirement: Wrong base class order is reported
When `wagtailmetadata` is installed, the system checks SHALL report a warning with id `wagtailmetadata.W001` for every installed page model that subclasses both the metadata mixin and Wagtail's `Page` but has `Page` before the mixin in its method resolution order. The warning SHALL name the model and give a hint with the correct order. Page models with the mixin before `Page` SHALL NOT be reported.

#### Scenario: Page listed before the mixin
- **GIVEN** a page model declared as `class MyPage(Page, MetadataPageMixin)`
- **WHEN** the system checks run
- **THEN** there is one `wagtailmetadata.W001` warning for `MyPage`
- **AND** its hint shows `class MyPage(MetadataPageMixin, Page)`

#### Scenario: Mixin listed before Page
- **GIVEN** a page model declared as `class MyPage(MetadataPageMixin, Page)`
- **WHEN** the system checks run
- **THEN** there is no `wagtailmetadata.W001` warning

#### Scenario: Checks still pass
- **GIVEN** a project whose only problem is a page model with the wrong order
- **WHEN** the system checks run
- **THEN** the result is a warning, not an error, so commands that run the checks keep running
