from django.shortcuts import render
from django.utils import timezone

import game.models
import user.models


def main(request):
    template = "homepage/main.html"
    now = timezone.now()
    started = game.models.Game.objects.started(now)[:7]
    not_started = game.models.Game.objects.not_started(now)[:7]

    most_rich = user.models.Profile.objects.most_rich()[:7]
    best_players = user.models.Profile.objects.best()[:7]
    context = {
        "started": started,
        "not_started": not_started,
        "most_rich": most_rich,
        "best_players": best_players,
    }
    return render(request, template, context)
