from django.shortcuts import render


import game.models
import user.models


def main(request):
    template = "homepage/main.html"
    started = game.models.Game.objects.started()[:7]
    public_lobby = game.models.Game.objects.public_lobby()[:7]
    private_lobby = game.models.Game.objects.private_lobby()[:7]
    if request.user.is_authenticated:
        user_current = game.models.Game.objects.current_user_in(request.user)
    else:
        user_current = None

    most_rich = user.models.Profile.objects.most_rich()[:7]
    best_players = user.models.Profile.objects.best()[:7]

    context = {
        "user_current_in": user_current,
        "started": started,
        "public_lobby": public_lobby,
        "private_lobby": private_lobby,
        "most_rich": most_rich,
        "best_players": best_players,
    }
    return render(request, template, context)
