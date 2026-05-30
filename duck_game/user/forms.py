from django.contrib.auth.forms import (
    UserChangeForm,
    UserCreationForm,
)
import django.forms

import user.models


class SignupForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        verbose_name = "регистрация"
        model = user.models.User
        fields = (
            user.models.User.username.field.name,
            user.models.User.email.field.name,
        )
        labels = {
            user.models.User.username.field.name: "Укажите имя пользователя",
            user.models.User.email.field.name: "Укажите email",
        }


class UserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = user.models.User
        fields = (user.models.User.username.field.name,)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        del self.fields[user.models.User.password.field.name]


class UpdateProfileForm(django.forms.ModelForm):
    class Meta:
        model = user.models.Profile
        fields = (user.models.Profile.image.field.name,)
        help_texts = {
            user.models.Profile.image.field.name: "Загрузите аватарку",
        }
        widgets = {
            user.models.Profile.image.field.name: django.forms.FileInput(
                attrs={
                    "class": "form-control-file",
                    "accept": "image/*",
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
