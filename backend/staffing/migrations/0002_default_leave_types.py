from django.db import migrations

DEFAULTS = [("Casual leave", 12), ("Sick leave", 10), ("Unpaid leave", None)]


def add(apps, schema_editor):
    LeaveType = apps.get_model("staffing", "LeaveType")
    for name, days in DEFAULTS:
        LeaveType.objects.get_or_create(name=name, defaults={"days_per_year": days})


class Migration(migrations.Migration):
    dependencies = [("staffing", "0001_initial")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
