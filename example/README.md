# Example

A minimal Wagtail project used to try out `wagtail-metadata-mixin` by hand.

Run it from the repository root with [uv](https://docs.astral.sh/uv/):

```shell
uv run python -m example.manage migrate
uv run python -m example.manage createsuperuser
uv run python -m example.manage runserver
```

The migrations create a Home page and make it the site root.
Then open <http://127.0.0.1:8000/admin/>, edit the Home page or add an Article
page under it, fill in its metadata on the Promote tab and view it on the site.
