# Tasks

## 1. Failing tests (red)

- [x] 1.1 In `tests/test_models.py`, add a test parametrized with `pytest.param(..., id="opengraph")` and `pytest.param(..., id="json_ld")`: publish the page with `page.save_revision().publish()`, change its title and save a draft with `save_revision()`, reload the live page from the database, build its metadata with `as_meta(RequestFactory().get("/"))` and read the modification date (`meta.modified_time`, or `dateModified` from the parsed JSON-LD). Assert that the draft's `latest_revision_created_at` differs from `last_published_at`, and that the date equals `last_published_at` (OpenGraph) or `last_published_at.isoformat()` (JSON-LD). No `sleep`: the two timestamps differ because they are taken at different moments. Verify: both cases fail on the current code with the draft's time.
- [x] 1.2 Add a test for a page that was never published through a revision (the `page` fixture): assert that `meta.modified_time` is `None` and the rendered `meta/meta.html` has no `article:modified_time`. Verify: it passes on the current code.

## 2. Fix (green)

- [x] 2.1 In `src/wagtailmetadata/models.py`, map `"modified_time"` in `MetadataPageMixin._metadata` and `"dateModified"` in `MetadataPageMixin._schema` to `last_published_at` instead of `latest_revision_created_at`. Verify: the tests from group 1 pass and `uv run -m pytest` passes in full.

## 3. Documentation

- [x] 3.1 Add an entry to the `3.1.4 (unreleased)` section of `CHANGES.rst`: `article:modified_time` and JSON-LD `dateModified` now come from the last publication, so saving a draft no longer changes them. Verify: the section keeps one heading and the entries render as a list.

## Workflow follow-up

- Archive the change after review.
