from django.db import migrations


def add_ring_item(apps, schema_editor):
    Item = apps.get_model("shop", "Item")
    Item.objects.get_or_create(
        effect="ring",
        defaults={
            "name": "Кольцо видимости",
            "price": 300,
            "description": "Подсмотреть вопрос, не открывая его. Таймер не запускается.",
        },
    )


def remove_ring_item(apps, schema_editor):
    Item = apps.get_model("shop", "Item")
    Item.objects.filter(effect="ring").delete()


class Migration(migrations.Migration):

    dependencies = [
        ("shop", "0002_item_effect"),
    ]

    operations = [
        migrations.RunPython(add_ring_item, remove_ring_item),
    ]
