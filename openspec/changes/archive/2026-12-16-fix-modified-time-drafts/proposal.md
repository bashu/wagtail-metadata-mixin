# Proposal

## Why

A page's modification date in the metadata comes from `latest_revision_created_at`, which changes whenever any revision is saved, including an unpublished draft. Saving a draft therefore changes `article:modified_time` and the JSON-LD `dateModified` of the live page, although visitors still see the old content. Search engines and link previews get a modification date for changes that are not public yet.

Reproduced on the current code: a page published at 15:29:56 and then given a draft at 15:29:57 shows 15:29:57 in both `article:modified_time` and `dateModified`.

## What Changes

- `MetadataPageMixin` takes the modification date from `last_published_at`, the time the live content was last published, for both `modified_time` (OpenGraph) and `dateModified` (JSON-LD).
- Drafts no longer affect the modification date.
- A page that has never been published through a revision has no `last_published_at`, so the tag is left out. This is the same as today for such pages, which also have no `latest_revision_created_at`.
- `CHANGES.rst` gets an entry in the existing `3.1.4 (unreleased)` section.

Nothing breaks for existing users. Subclasses that declare their own `_metadata` or `_schema` keep their own mapping. Sites whose editors save drafts will see the modification date go back to the last publication, which is the intended fix.

## Capabilities

### New Capabilities

- `publication-dates`: which dates the metadata reports for a page (published, modified, expires) and where they come from, starting with the modification date.

### Modified Capabilities

None.

## Impact

- Code: `src/wagtailmetadata/models.py` (`MetadataPageMixin._metadata` and `_schema`).
- Tests: `tests/test_models.py`.
- Docs: `CHANGES.rst`.
- Dependencies: none.
