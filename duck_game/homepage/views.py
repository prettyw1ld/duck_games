from django.core.paginator import Paginator
from django.shortcuts import render

import game.models
import user.models


def paginate_by_start_time(request, qs, page_param, per_page=7):
    page = request.GET.get(page_param, 1)
    qs = qs.order_by("-start_time")
    paginator = Paginator(qs, per_page)
    return paginator.get_page(page)


def main(request):
    template = "homepage/main.html"
    started = paginate_by_start_time(
        request,
        game.models.Game.objects.started(),
        "started_page",
    )
    public_lobby = paginate_by_start_time(
        request,
        game.models.Game.objects.public_lobby(),
        "public_page",
    )
    private_lobby = paginate_by_start_time(
        request,
        game.models.Game.objects.private_lobby(),
        "private_page",
    )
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
