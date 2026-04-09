from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

import game.models
import game.forms


def check_game_ended(cur_game):
    ended = not game.models.Question.objects.filter(
        game=cur_game,
        status=game.models.QuestionStatus.NOT_ANSWERED,
    )

    if ended:
        cur_game.is_ended = True


def skip_move(player):
    game.models.Question.objects.filter(
        game=player.game,
        status=game.models.QuestionStatus.WAITING,
    ).update(status=game.models.QuestionStatus.WRONG)
    player.question_expires_at = None
    player.save()
    players_count = game.models.Player.objects.filter(game=player.game).count()
    player.game.move = (player.game.move % players_count) + 1
    check_game_ended(player.game)
    player.game.save()


@login_required
def play(request, game_id: int):
    template = "game/player.html"

    cur_game = get_object_or_404(game.models.Game, pk=game_id)

    player = get_object_or_404(
        game.models.Player.objects.all(),
        user=request.user,
    )

    now = timezone.now()
    if cur_game.start_time > now:
        return redirect("game:waiting", game_id=cur_game.id)

    if cur_game.is_ended:
        return redirect("game:results", game_id=cur_game.id)

    if player.question_expires_at and player.question_expires_at < now:
        skip_move(player)
        return redirect("game:play", game_id=cur_game.id)

    categories = game.models.QuestionCategory.objects.filter(
        game=cur_game,
    ).prefetch_related(
        Prefetch(
            "question_set",
            queryset=game.models.Question.objects.filter(game=cur_game).order_by(
                "reward",
            ),
        ),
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


@login_required
def answer(request, questions_id: int):
    template = "game/answer.html"

    question_obj = get_object_or_404(game.models.Question, pk=questions_id)
    cur_game = question_obj.game

    try:
        player = game.models.Player.objects.get(
            game=cur_game,
            user=request.user,
            priority=cur_game.move,
        )
    except game.models.Player.DoesNotExist:
        return redirect("game:play", game_id=cur_game.id)

    now = timezone.now()
    if cur_game.start_time > now:
        return redirect("game:waiting", game_ida=cur_game.id)

    if player.question_expires_at and player.question_expires_at < now:
        skip_move(player)
        return redirect("game:play", game_id=cur_game.id)

    if (
        player.question_expires_at
        and question_obj.status == game.models.QuestionStatus.WAITING
    ):
        pass
    elif (
        not player.question_expires_at
        and question_obj.status == game.models.QuestionStatus.NOT_ANSWERED
    ):
        question_obj.status = game.models.QuestionStatus.WAITING
        player.question_expires_at = timezone.now() + timezone.timedelta(minutes=1)
        question_obj.save()
        player.save()
    else:
        return redirect("game:play", game_id=cur_game.id)

    form = game.forms.AnswerForm(request.POST or None)
    form.instance.question = question_obj
    form.instance.player = player

    if request.method == "POST" and form.is_valid():
        form.save()

        answer_text = form.cleaned_data["answer"]

        if answer_text == question_obj.right_answer.lower():
            question_obj.status = game.models.QuestionStatus.OK
            player.result += question_obj.reward
        else:
            question_obj.status = game.models.QuestionStatus.WRONG

        player.question_expires_at = None
        player.save()
        question_obj.save()

        players_count = game.models.Player.objects.filter(game=cur_game).count()
        cur_game.move = (cur_game.move % players_count) + 1
        check_game_ended(cur_game)
        cur_game.save()

        return redirect("game:play", game_id=cur_game.id)

    context = {
        "form": form,
        "question": question_obj,
        "game": cur_game,
        "current_player": player,
    }
    return render(request, template, context)


def waiting(request, game_id: int):
    template = "game/waiting.html"
    context = {}
    return render(request, template, context)


def visit(request, game_id: int):  # ЗАГЛУШКА, ПЕРЕДЕЛАТЬ
    template = "game/visit.html"
    context = {}
    return render(request, template, context)


def results(request, game_id: int):  # ЗАГЛУШКА, ПЕРЕДЕЛАТЬ
    template = "game/results.html"
    context = {}
    return render(request, template, context)
