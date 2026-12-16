# publication-dates Specification

## Purpose

Describes which dates the metadata of a page that uses `MetadataPageMixin` reports, such as when it was published or last modified, and where they come from, so that the dates match the content visitors can see.

## Requirements

### Requirement: Modification date reflects the published content
The modification date in a page's metadata, both `modified_time` for OpenGraph and `dateModified` for JSON-LD, SHALL be the time the page's live content was last published (`last_published_at`). Saving a revision without publishing it SHALL NOT change it.

#### Scenario: Draft saved after publishing
- **GIVEN** a page that was published
- **AND** a draft revision was saved after that without publishing
- **WHEN** the metadata of the live page is built
- **THEN** `modified_time` equals the page's `last_published_at`
- **AND** the JSON-LD `dateModified` is `last_published_at` in ISO 8601 format

#### Scenario: Republished page
- **GIVEN** a page that was published again after an edit
- **WHEN** the metadata of the live page is built
- **THEN** `modified_time` equals the time of the latest publication

#### Scenario: Page never published through a revision
- **GIVEN** a live page with no `last_published_at`
- **WHEN** the metadata is built
- **THEN** there is no modification date and no `article:modified_time` tag
