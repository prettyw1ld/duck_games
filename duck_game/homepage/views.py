from django.shortcuts import render
from django.utils import timezone

import game.models
import user.models


def main(request):
    template = "homepage/main.html"
    now = timezone.now()

    started = game.models.Game.objects.started(now)[:7]
    public_lobby = game.models.Game.objects.public_lobby()[:7]
    private_lobby = game.models.Game.objects.private_lobby()[:7]

    most_rich = user.models.Profile.objects.most_rich()[:7]
    best_players = user.models.Profile.objects.best()[:7]
    context = {
        "started": started,
        "public_lobby": public_lobby,
        "private_lobby": private_lobby,
        "most_rich": most_rich,
        "best_players": best_players,
    }
    return render(request, template, context)
