from django.db import migrations

STARTERS = [
    "Salaries", "Rent", "Electricity and water", "Stationery and printing", "Repairs and maintenance",
    "Transport", "Events and activities", "Other",
]


def add(apps, schema_editor):
    Category = apps.get_model("expenses", "ExpenseCategory")
    for name in STARTERS:
        Category.objects.get_or_create(name=name)


class Migration(migrations.Migration):
    dependencies = [("expenses", "0001_initial")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
