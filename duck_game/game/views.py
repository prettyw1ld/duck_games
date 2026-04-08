from django.shortcuts import get_object_or_404, redirect, render, reverse

import game.models


def play(request, game_id: int):  # ЗАГЛУШКА, ПЕРЕДЕЛАТЬ TODO
    template = "game/player.html"
    cur_game = get_object_or_404(
        game.models.Game.objects.all(),
        pk=game_id,
    )
    questions = game.models.Question.objects.filter(game=cur_game).order_by(
        "catrgory",
        "reward",
    )  # <- ВАЖНА СОРТИРОВКА WARN
    players = game.models.Player.objects.filter(game=cur_game)
    context = {  # <- ВНИМАНИЕ НА КОНТЕКСТ WARN
        "questions": questions,
        "players": players,
        "status": "ходит (кто-то)",
    }
    return render(request, template, context)


def answer(request, questions_id: int):  # ЗАГЛУШКА, ПЕРЕДЕЛАТЬ TODO
    question = get_object_or_404(
        (game.models.Question.objects.all()),
        pk=questions_id,
    )
    question.status = game.models.QuestionStatus.OK
    question.save()
    cur_game = question.game
    return redirect(reverse("game:play", args=[cur_game.id]))


def visit(request, game_id: int):  # ЗАГЛУШКА, ПЕРЕДЕЛАТЬ
    template = "game/visit.html"
    context = {}
    return render(request, template, context)


def results(request, game_id: int):  # ЗАГЛУШКА, ПЕРЕДЕЛАТЬ
    template = "game/results.html"
    context = {}
    return render(request, template, context)
