from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render, reverse
import shop.models

import user.forms
import user.models


def signup(request):
    template = "users/signup.html"

    form = user.forms.SignupForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect(reverse("users:login"))

    context = {
        "form": form,
    }

    return render(request, template, context)


@login_required
def profile(request):
    template = "users/profile.html"
    user_form = user.forms.UserChangeForm(request.POST or None, instance=request.user)
    profile, _ = user.models.Profile.objects.get_or_create(user=request.user)
    profile_form = user.forms.UpdateProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user.profile,
    )

    if request.method == "POST" and user_form.is_valid():
        user_form.save()
        profile_form.save()

    return render(
        request,
        template,
        {
            "user_form": user_form,
            "profile_form": profile_form,
        },
    )


@login_required
def inventory(request):
    template = "users/inventory.html"
    items = shop.models.UserItem.objects.filter(user=request.user, is_used=False)
    return render(request, template, {"items": items})
