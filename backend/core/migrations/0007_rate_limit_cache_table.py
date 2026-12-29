"""The table behind CACHES["default"], which holds the rate limit counts shared by all Gunicorn workers."""

from django.core.management import call_command
from django.db import migrations


def create(apps, schema_editor):
    call_command("createcachetable", "lkms_cache", database=schema_editor.connection.alias, verbosity=0)


class Migration(migrations.Migration):
    dependencies = [("core", "0006_website_map_social_gallery")]

    operations = [
        migrations.RunPython(create, migrations.RunPython.noop),
    ]
