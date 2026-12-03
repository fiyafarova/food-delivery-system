from django.db import migrations


def seed_codes(apps, schema_editor):
    Promo = apps.get_model("core", "Promo")
    for code, percent in [("BITE5", 5), ("BITE10", 10), ("LUNCH15", 15), ("TASTY20", 20), ("BITE25", 25)]:
        # Preserve any promotion already configured by the team, including case variants.
        if not Promo.objects.using(schema_editor.connection.alias).filter(code__iexact=code).exists():
            Promo.objects.using(schema_editor.connection.alias).create(
                code=code, discount_type="Percentage", discount_value=percent, is_active=True)


class Migration(migrations.Migration):
    dependencies = [("core", "0008_foodorder_payment_card")]
    operations = [migrations.RunPython(seed_codes, migrations.RunPython.noop)]
