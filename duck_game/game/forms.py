from django import forms

import game.models


class AnswerForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.visible_fields():
            field.field.widget.attrs["class"] = "form-control text-center"

    class Meta:
        model = game.models.Answer

        fields = (
            game.models.Answer.answer.field.name,
        )

        labels = {
            game.models.Answer.answer.field.name: "",
        }
