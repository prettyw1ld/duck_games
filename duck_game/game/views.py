from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http.response import HttpResponseNotFound
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

import game.events
import game.forms
import game.models


def end_game(cur_game):
    cur_game.is_ended = True
    game.events.end_game(cur_game)

    players = cur_game.players.select_related("user", "user__profile").only(
        "result",
        "user__profile__raiting",
    )

    total_result = 0

    for p in players:
        total_result += abs(p.result)

    mean = total_result // players.count()

    for p in players:
        if p.result < mean:
            p.user.profile.raiting -= 17
        else:
            p.user.profile.raiting += 100 * p.result // total_result

        p.user.profile.balace += 10000 * p.result // total_result
        p.user.profile.save()


def check_game_ended(cur_game):
    ended = not game.models.Question.objects.filter(
        game=cur_game,
        status=game.models.QuestionStatus.NOT_ANSWERED,
    )

    if ended:
        end_game(cur_game)


def skip_move(player):
    question = game.models.Question.objects.get(
        game=player.game,
        status=game.models.QuestionStatus.WAITING,
    )
    question.status = game.models.QuestionStatus.WRONG
    question.save()
    player.question_expires_at = None
    player.save()
    players_count = game.models.Player.objects.filter(game=player.game).count()
    player.game.move = (player.game.move % players_count) + 1
    check_game_ended(player.game)
    player.game.save()
    game.events.question_status(question)
    game.events.change_move(
        game.models.Player.objects.get(priority=player.game.move),
    )


@login_required
def play(request, game_id: int):
    template = "game/player.html"

    cur_game = get_object_or_404(game.models.Game.objects.for_play(), pk=game_id)

    player = game.models.Player.objects.check_current(request.user, cur_game)

    now = timezone.now()
    if cur_game.start_time > now:
        return redirect("game:waiting", game_id=cur_game.id)

    if cur_game.is_ended:
        return redirect("game:results", game_id=cur_game.id)

    if player.question_expires_at and player.question_expires_at < now:
        skip_move(player)
        messages.info(
            request,
            "<span style='color:red;'>Время вышло!</span>",
        )
        return redirect("game:play", game_id=cur_game.id)

    questions = cur_game.questions.all()
    players = cur_game.players.all()

    current_player = players.filter(priority=cur_game.move).first()

    context = {
        "questions": questions,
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
        messages.info(
            request,
            "<span style='color:red;'>Время вышло!</span>",
        )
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
        game.events.question_status(question_obj)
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
            messages.info(
                request,
                "Ответ <span style='color:lime;'>верный!</span>"
                f"<span style='color:gold;'>+{question_obj.reward}</span>",
            )
        else:
            question_obj.status = game.models.QuestionStatus.WRONG
            messages.info(
                request,
                "Ответ <span style='color:red;'>неверный!</span>",
            )

        player.question_expires_at = None
        player.save()
        question_obj.save()

        players_count = game.models.Player.objects.filter(game=cur_game).count()
        cur_game.move = (cur_game.move % players_count) + 1
        check_game_ended(cur_game)
        cur_game.save()

        game.events.answer(
            form.instance,
            game.models.Player.objects.get(priority=cur_game.move).user.username,
        )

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


def visit(request, game_id: int):
    template = "game/visit.html"
    now = timezone.now()
    cur_game = get_object_or_404(game.models.Game.objects.visit(), pk=game_id)
    if cur_game.start_time > now:
        return redirect("game:waiting", game_id=game_id)

    if cur_game.is_ended:
        return redirect("game:results", game_id=game_id)

    players = cur_game.players.all()
    questions = cur_game.questions.all()
    context = {
        "game": game,
        "players": players,
        "questions": questions,
    }
    return render(request, template, context)


def results(request, game_id: int):
    template = "game/results.html"
    cur_game = get_object_or_404(
        game.models.Game.objects.for_end(),
        pk=game_id,
    )

    if not cur_game.is_public:
        if not request.user:
            return HttpResponseNotFound()

        user = request.user
        if user != cur_game.creator:
            get_object_or_404(
                game.models.Player.objects.all(),
                game=cur_game,
                user=user,
            )

    players = cur_game.players.all()
    context = {
        "players": players,
    }
    return render(request, template, context)


@login_required
def create_game(request):
    template = "game/create_game.html"
    form = game.forms.CreateGameForm(
        request.POST or None,
        initial={"start_time": timezone.now().strftime("%Y-%m-%dT%H:%M")},
    )
    if request.method == "POST" and form.is_valid():
        new_game = form.save(commit=False)
        new_game.creator = request.user
        new_game.save()
        return redirect("game:play", game_id=new_game.id)

    context = {"form": form}
    return render(request, template, context)


def answer_details(request, question_id):
    template = "game/answer_details.html"
    question = get_object_or_404(
        game.models.Question,
        pk=question_id,
    )

    if not question.game.is_public:
        return HttpResponseNotFound()

    # if not question.status == game.models.QuestionStatus.NOT_ANSWERED:
    #     return HttpResponseNotFound()

    answer = question.answers.first()

    context = {
        "answer": answer,
        "question": question,
    }

    return render(request, template, context)
