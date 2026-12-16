from django.apps.registry import Apps
from django.db import migrations
from django.db.backends.base.schema import BaseDatabaseSchemaEditor


def create_homepage(apps: Apps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    """Replace Wagtail's default welcome page with a HomePage and make it the site root."""
    ContentType = apps.get_model("contenttypes", "ContentType")
    Page = apps.get_model("wagtailcore", "Page")
    Site = apps.get_model("wagtailcore", "Site")
    HomePage = apps.get_model("homepage", "HomePage")

    # Leave a database that already has pages of its own untouched.
    welcome_page = Page.objects.filter(
        content_type__app_label="wagtailcore",
        content_type__model="page",
        slug="home",
        depth=2,
        numchild=0,
    ).first()

    if welcome_page is None or HomePage.objects.exists():
        return

    # The new page takes the welcome page's place in the tree, so the root's
    # child count stays the same. Deleting the page also deletes its site.
    path, url_path, locale_id = welcome_page.path, welcome_page.url_path, welcome_page.locale_id
    welcome_page.delete()

    homepage_content_type, _ = ContentType.objects.get_or_create(app_label="homepage", model="homepage")
    homepage = HomePage.objects.create(
        title="Home",
        draft_title="Home",
        slug="home",
        content_type=homepage_content_type,
        locale_id=locale_id,
        path=path,
        depth=2,
        numchild=0,
        url_path=url_path,
    )
    Site.objects.create(hostname="localhost", root_page=homepage, is_default_site=True)


def remove_homepage(apps: Apps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    """Put Wagtail's default welcome page and site back in place of the HomePage."""
    ContentType = apps.get_model("contenttypes", "ContentType")
    Page = apps.get_model("wagtailcore", "Page")
    Site = apps.get_model("wagtailcore", "Site")
    HomePage = apps.get_model("homepage", "HomePage")

    homepage = HomePage.objects.filter(slug="home", depth=2, numchild=0).first()

    if homepage is None:
        return

    path, url_path, locale_id = homepage.path, homepage.url_path, homepage.locale_id
    homepage.delete()

    page_content_type, _ = ContentType.objects.get_or_create(app_label="wagtailcore", model="page")
    welcome_page = Page.objects.create(
        title="Welcome to your new Wagtail site!",
        draft_title="Welcome to your new Wagtail site!",
        slug="home",
        content_type=page_content_type,
        locale_id=locale_id,
        path=path,
        depth=2,
        numchild=0,
        url_path=url_path,
    )
    Site.objects.create(hostname="localhost", root_page=welcome_page, is_default_site=True)


class Migration(migrations.Migration):
    dependencies = [
        ("homepage", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_homepage, remove_homepage),
    ]
