from django.db import migrations

ITEMS = [
    {
        "effect": "shield",
        "name": "Щит",
        "price": 200,
        "description": "Защищает от потери очков при неверном ответе.",
    },
    {
        "effect": "double",
        "name": "Удвоитель",
        "price": 250,
        "description": "Удваивает награду за правильный ответ.",
    },
    {
        "effect": "execute",
        "name": "Казнь",
        "price": 350,
        "description": "Снимает 100 очков у следующего игрока при правильном ответе.",
    },
]


def add_items(apps, schema_editor):
    Item = apps.get_model("shop", "Item")
    for data in ITEMS:
        Item.objects.get_or_create(
            effect=data["effect"],
            defaults={
                "name": data["name"],
                "price": data["price"],
                "description": data["description"],
            },
        )


def remove_items(apps, schema_editor):
    Item = apps.get_model("shop", "Item")
    for data in ITEMS:
        Item.objects.filter(effect=data["effect"]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("shop", "0003_ring_item"),
    ]

    operations = [
        migrations.RunPython(add_items, remove_items),
    ]
