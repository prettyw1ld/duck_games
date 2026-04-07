from django.shortcuts import render


def play(request, game_id: int):
    template = "game/play.html"
    context = {}
    return render(request, template, context)


def visit(request, game_id: int):
    template = "game/visit.html"
    context = {}
    return render(request, template, context)


def results(request, game_id: int):
    template = "game/results.html"
    context = {}
    return render(request, template, context)
