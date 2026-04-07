from django.contrib.auth.forms import UserCreationForm

import user.models


class SignupForm(UserCreationForm):
    def __init__(self, *args, **kwagrs):
        super().__init__(*args, **kwagrs)
        for field in self.visible_fields():
            field.field.widget.attrs["class"] = "form-control"

    class Meta(UserCreationForm.Meta):
        verbose_name = "Форма регистрации"
        model = user.models.User
        fields = (user.models.User.username.field.name,)

        labels = {
            user.models.User.username.field.name: "Имя",
        }
