from django.shortcuts import redirect, render, reverse

import user.forms


def signup(request):
    template = "users/signup.html"

    form = user.forms.SignupForm(request.POST or None)

    if form.is_valid() and request.method == "POST":
        form.save()
        return redirect(reverse("users:login"))

    context = {
        "form": form,
    }

    return render(request, template, context)
