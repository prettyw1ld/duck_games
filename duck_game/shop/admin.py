from django.contrib import admin
import shop.models


@admin.register(shop.models.Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = (
        shop.models.Item.name.field.name,
        shop.models.Item.price.field.name,
        shop.models.Item.image.field.name,
    )


@admin.register(shop.models.UserItem)
class UserItemAdmin(admin.ModelAdmin):
    list_display = (
        shop.models.UserItem.user.field.name,
        shop.models.UserItem.item.field.name,
        shop.models.UserItem.is_used.field.name,
        shop.models.UserItem.bought_at.field.name,
    )
