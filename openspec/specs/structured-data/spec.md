# structured-data Specification

## Purpose

Describes how a Wagtail page that uses the metadata mixin exposes its Schema.org data as a JSON-LD block in the rendered HTML, and what that block guarantees to browsers and to search engines.

## Requirements

### Requirement: JSON-LD cannot break out of its script element
When JSON-LD output is enabled, the JSON-LD block rendered for a page SHALL NOT contain the characters `<`, `>` or `&` taken from page data. Each such character SHALL be written as its JSON Unicode escape (`\u003C`, `\u003E`, `\u0026`), so that no page value can close the script element or start new markup.

#### Scenario: Title tries to close the script element
- **GIVEN** JSON-LD output is enabled
- **WHEN** a page titled `x</script><script>alert(1)</script>` is rendered with the standard metadata template
- **THEN** the HTML contains exactly one opening `<script` tag and one `</script>` tag for the JSON-LD block
- **AND** the JSON-LD block contains `\u003C/script\u003E` in place of `</script>`

#### Scenario: Every editor-controlled schema field is escaped
- **GIVEN** JSON-LD output is enabled
- **WHEN** a page whose SEO title, search description and owner's full name each contain `<`, `>` and `&` is rendered with the standard metadata template
- **THEN** none of those characters appears unescaped inside the JSON-LD block

#### Scenario: Data without special characters is unchanged
- **GIVEN** JSON-LD output is enabled
- **WHEN** a page whose schema values contain no `<`, `>` or `&` is rendered
- **THEN** the JSON-LD block is identical to the one produced before this change

### Requirement: JSON-LD keeps the page's data intact
The escaped JSON-LD block SHALL be valid JSON. Parsing it SHALL give back exactly the original values from the page, including any `<`, `>` and `&`, together with the `@context` and `@type` keys.

#### Scenario: Escaped values parse back to the originals
- **GIVEN** JSON-LD output is enabled
- **WHEN** the JSON-LD block of a page with `<`, `>` and `&` in its title, description and author name is parsed as JSON
- **THEN** the parsed `name`, `headline`, `description` and `author` values equal the original strings
- **AND** the parsed data has `@context` set to `http://schema.org` and `@type` set to the page's Schema.org type

### Requirement: Existing templates keep working
Projects SHALL get the escaped JSON-LD by including the standard metadata template as before, with no change to their templates or settings.

#### Scenario: Standard include renders the safe block
- **GIVEN** a project template that renders the metadata with `{% include "meta/meta.html" %}`
- **WHEN** a page using the mixin is rendered
- **THEN** the JSON-LD block in the response is escaped as required above
