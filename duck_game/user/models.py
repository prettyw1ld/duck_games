import django.contrib.auth.models
from django.db import models
from sorl import thumbnail


class User(django.contrib.auth.models.User):
    class Meta:
        proxy = True


class ProfileManager(models.Manager):
    def most_rich(self):
        return (
            self.only("balance", "user__username")
            .select_related("user")
            .order_by("-balance")
        )

    def best(self):
        return (
            self.only("raiting", "user__username")
            .select_related("user")
            .order_by("-raiting")
        )


class Profile(models.Model):
    objects = ProfileManager()

    def image_path(self, filename):
        return f"users/{self.user.id}/{filename}"

    user = models.OneToOneField(
        to=User,
        on_delete=models.CASCADE,
        verbose_name="пользователь",
        related_name="profile",
    )

    image = models.ImageField(
        "аватарка",
        upload_to=image_path,
        blank=True,
        null=True,
    )

    raiting = models.IntegerField(
        "рейтинг",
        default=0,
    )
    balance = models.IntegerField(
        "баланс",
        default=0,
    )

    def get_avatar(self):
        if not self.image:
            return ""

        return thumbnail.get_thumbnail(
            self.image,
            "300x300",
            crop="center",
            quality=51,
        )
