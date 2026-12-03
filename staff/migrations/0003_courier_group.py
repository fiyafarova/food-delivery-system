from django.db import migrations


def create_group(apps, schema_editor):
    apps.get_model("auth", "Group").objects.get_or_create(name="Courier")

def delete_group(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("staff", "0002_temporary_password"),
    ]

    operations = [
        migrations.RunPython(create_group, delete_group),
    ]