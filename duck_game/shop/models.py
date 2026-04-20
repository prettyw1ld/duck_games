from django.db import models
from sorl import thumbnail

import user.models


class Item(models.Model):
    def image_path(self, filename):
        return f"shop/items/{filename}"

    image = models.ImageField("картинка", upload_to=image_path, blank=True)
    name = models.CharField("название")
    price = models.IntegerField("цена", default=0)
    description = models.CharField("описание", blank=True)
    effect = models.CharField("эффект", blank=True)

    class Meta:
        verbose_name = "предмет"
        verbose_name_plural = "предметы"

    def get_image(self):
        if not self.image:
            return ""

        return thumbnail.get_thumbnail(
            self.image,
            "300x300",
            crop="center",
            quality=51,
        )


class UserItem(models.Model):
    user = models.ForeignKey(
        to=user.models.User,
        on_delete=models.CASCADE,
        related_name="items",
    )
    item = models.ForeignKey(
        to=Item,
        on_delete=models.CASCADE,
    )
    is_used = models.BooleanField("использован", default=False)
    bought_at = models.DateTimeField("куплено", auto_now_add=True)

    class Meta:
        verbose_name = "предмет пользователя"
        verbose_name_plural = "предметы пользователей"
