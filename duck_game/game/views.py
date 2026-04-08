from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Prefetch

import game.models


def play(request, game_id: int):
    template = "game/player.html"
    cur_game = get_object_or_404(game.models.Game, pk=game_id)

    categories = game.models.QuestionCategory.objects.filter(
        game=cur_game
    ).prefetch_related(
        Prefetch(
            "question_set",
            queryset=game.models.Question.objects.filter(game=cur_game).order_by(
                "reward"
            ),
        )
    )
    players = game.models.Player.objects.filter(game=cur_game).order_by("priority")

    current_player = players.filter(priority=cur_game.move).first()

    context = {
        "categories": categories,
        "players": players,
        "status": (
            f"Ходит: {current_player.user.username}"
            if current_player
            else "Игра завершена"
        ),
        "current_player": current_player,
        "game": cur_game,
    }
    return render(request, template, context)


def answer(request, questions_id: int):
    question_obj = get_object_or_404(game.models.Question, pk=questions_id)
    cur_game = question_obj.game

    if question_obj.status != game.models.QuestionStatus.NOT_ANSWERED:
        return redirect("game:play", game_id=cur_game.id)

    current_player = game.models.Player.objects.filter(
        game=cur_game,
        priority=cur_game.move,
    ).first()

    if request.method == "POST" and current_player.user_id == request.user.id:
        user_answer = request.POST.get("answer", "").strip()

        game.models.Answer.objects.create(
            answer=user_answer,
            player=current_player,
            question=question_obj,
        )

        if user_answer.lower() == question_obj.right_answer.lower():
            question_obj.status = game.models.QuestionStatus.OK
            current_player.result += question_obj.reward
            current_player.save()
        else:
            question_obj.status = game.models.QuestionStatus.WRONG

        question_obj.save()

        players_count = game.models.Player.objects.filter(game=cur_game).count()
        cur_game.move = (cur_game.move % players_count) + 1
        cur_game.save()

        return redirect("game:play", game_id=cur_game.id)

    context = {
        "question": question_obj,
        "game": cur_game,
        "current_player": current_player,
    }
    return render(request, "game/answer.html", context)


def visit(request, game_id: int):  # ЗАГЛУШКА, ПЕРЕДЕЛАТЬ
    template = "game/visit.html"
    context = {}
    return render(request, template, context)


def results(request, game_id: int):  # ЗАГЛУШКА, ПЕРЕДЕЛАТЬ
    template = "game/results.html"
    context = {}
    return render(request, template, context)
