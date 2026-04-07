import django.contrib.auth.models
from django.db import models


class User(django.contrib.auth.models.User):
    class Meta:
        proxy = True


class Profile(models.Model):
    def image_path(self, filename):
        return f"users/{self.user.id}/{filename}"

    user = models.OneToOneField(
        to=User,
        on_delete=models.CASCADE,
        verbose_name="пользователь",
        related_name="profile",
    )

    image = models.ImageField(
        upload_to=image_path,
        blank=True,
        null=True,
    )
