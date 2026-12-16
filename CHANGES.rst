Changes
-------

3.2.0 (2026-12-16)
~~~~~~~~~~~~~~~~~~

* Fixed a relative ``META_DEFAULT_IMAGE`` to resolve against ``META_IMAGE_URL``
  (``STATIC_URL`` by default), as django-meta documents, instead of against the
  page URL. Sites that relied on the old result, such as ``media/default.png``
  working on the home page, should use an absolute path like
  ``/media/default.png``.
* Added the ``wagtailmetadata.W001`` system check, which warns when a page model
  lists ``Page`` before ``MetadataPageMixin``, so ``meta`` never reaches the
  template.

3.1.4 (2026-12-16)
~~~~~~~~~~~~~~~~~~

* Fixed ``get_context()`` to accept the extra arguments Wagtail passes to it and pass
  them on, so routable page routes that render with arguments no longer fail with
  ``TypeError``.
* Fixed the site name: an empty Wagtail site name now falls back to
  ``WAGTAIL_SITE_NAME``, and when no name is set ``og:site_name`` is left out
  instead of showing ``get_meta_site_name``.
* Fixed ``article:modified_time`` and JSON-LD ``dateModified`` to come from the last
  publication (``last_published_at``), so saving a draft no longer changes them.

3.1.3 (2026-12-16)
~~~~~~~~~~~~~~~~~~

* Security: fixed stored XSS through JSON-LD when ``META_USE_JSON_LD_SCHEMA`` is on.
  A page title, SEO title, search description or owner name containing ``</script>``
  could inject a script into the page. The JSON-LD now escapes ``<``, ``>`` and ``&``
  as JSON Unicode escapes and still parses to the same data.

3.1.2 (2026-12-16)
~~~~~~~~~~~~~~~~~~

* Added Wagtail 8.1 support.
* Switched the build backend from setuptools to hatchling and moved the package to a ``src/`` layout.

3.1.1 (2026-10-10)
~~~~~~~~~~~~~~~~~~

* No changes.

3.1.0 (2026-10-10)
~~~~~~~~~~~~~~~~~~

* Dropped Python 3.10 support; Python 3.11 is now the minimal supported version.

3.0.2 (2026-08-29)
~~~~~~~~~~~~~~~~~~

* Added Wagtail 8.0 support.

3.0.1 (2026-08-15)
~~~~~~~~~~~~~~~~~~

* Added og/twitter/schemaorg title and description fields, JSON-LD toggle, and OG
  type/app_id/profile_id/publisher/author_url fields, matching django-meta's current API.
* Added full support for schema.org in JSON-LD format via the ``_schema`` attribute.
* Fixed ``get_meta_image_width()``/``get_meta_image_height()`` to build off a rendition,
  consistent with ``get_meta_image()``.
* Fixed ``get_meta_site_name()``, ``get_domain()`` and ``build_absolute_uri()`` to no
  longer crash silently when used on a non-``Page`` model.

3.0.0 (2026-08-15)
~~~~~~~~~~~~~~~~~~

* Bumped requirements: Wagtail 6.3+, Django 5.2/6.0/6.1, Python 3.10+, django-meta 2.5+.

2.0.2 (2021-11-29)
~~~~~~~~~~~~~~~~~~

* Fixed stupid typo.

2.0.1 (2021-11-29)
~~~~~~~~~~~~~~~~~~

* Added ru translation.

2.0.0 (2021-11-28)
~~~~~~~~~~~~~~~~~~

* Added Wagtail 2.15 and Django 3.2 support.
* Dropped Wagtail 2.7 support.
