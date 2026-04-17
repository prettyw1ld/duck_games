from django import forms

import game.models


class BootstrapFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if not isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "form-control"


class JoinGameForm(BootstrapFormMixin, forms.Form):
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(),
    )


class CreateGameForm(BootstrapFormMixin, forms.ModelForm):
    start_time = forms.DateTimeField(
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"},
            format="%Y-%m-%dT%H:%M",
        ),
        input_formats=["%Y-%m-%dT%H:%M"],
    )

    class Meta:
        model = game.models.Game
        fields = (
            game.models.Game.name.field.name,
            game.models.Game.start_time.field.name,
            game.models.Game.is_public.field.name,
            game.models.Game.max_players.field.name,
            game.models.Game.password.field.name,
        )


class AnswerForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.visible_fields():
            field.field.widget.attrs["class"] = "form-control text-center"

    class Meta:
        model = game.models.Answer

        fields = (game.models.Answer.answer.field.name,)

        labels = {
            game.models.Answer.answer.field.name: "",
        }
