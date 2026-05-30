from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.http.response import HttpResponseNotFound
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from shop.models import UserItem

import game.events
import game.forms
import game.models


def end_game(cur_game):
    cur_game.is_ended = True
    game.events.end_game(cur_game)

    players = cur_game.players.select_related("user", "user__profile").only(
        "result",
        "user__profile__rating",
    )

    total_result = 0

    for p in players:
        total_result += abs(p.result)

    mean = total_result // players.count()

    for p in players:
        if p.result < mean:
            p.user.profile.rating -= 17
        else:
            if total_result == 0:
                total_result = 1

            p.user.profile.rating += 100 * p.result // total_result

        p.user.profile.balance += 1000 * p.result // total_result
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
    player.save(update_fields=["question_expires_at"])
    players_count = game.models.Player.objects.filter(game=player.game).count()
    player.game.move = (player.game.move % players_count) + 1
    check_game_ended(player.game)
    player.game.save()
    game.events.question_status(question)
    game.events.change_move(
        game.models.Player.objects.get(game=player.game, priority=player.game.move),
    )


@login_required
def play(request, game_id: int):
    template = "game/player.html"

    cur_game = get_object_or_404(game.models.Game.objects.for_play(), pk=game_id)

    if cur_game.creator_id == request.user.pk:
        return redirect("game:visit", game_id=cur_game.id)

    player = game.models.Player.objects.check_current(request.user, cur_game)

    if not cur_game.is_started:
        return redirect("game:waiting", game_id=cur_game.id)

    if cur_game.is_ended:
        return redirect("game:results", game_id=cur_game.id)

    now = timezone.now()

    if player.question_expires_at and player.question_expires_at < now:
        skip_move(player)
        messages.info(
            request,
            "<span style='color:red;'>Время вышло!</span>",
        )
        return redirect("game:play", game_id=cur_game.id)

    questions = cur_game.questions.all()
    players = cur_game.players.all()

    current_player = game.models.Player.objects.current_move(cur_game)

    categories = {}
    for q in questions:
        cat = q.category
        if cat.pk not in categories:
            categories[cat.pk] = {"name": cat.name, "questions": []}

        categories[cat.pk]["questions"].append(q)

    categories_list = list(categories.values())

    max_q = max((len(c["questions"]) for c in categories_list), default=0)
    question_rows = [
        [
            cat["questions"][i] if i < len(cat["questions"]) else None
            for cat in categories_list
        ]
        for i in range(max_q)
    ]

    ring_item = UserItem.objects.filter(
        user=request.user,
        is_used=False,
        item__effect="ring",
    ).first()

    context = {
        "questions": questions,
        "categories_list": categories_list,
        "question_rows": question_rows,
        "players": players,
        "status": (
            f"Ходит: {current_player.user.username}"
            if current_player
            else "Игра завершена"
        ),
        "current_player": current_player,
        "game": cur_game,
        "ring_item": ring_item,
    }
    return render(request, template, context)


@login_required
def answer(request, questions_id: int):
    template = "game/answer.html"

    question_obj = get_object_or_404(game.models.Question, pk=questions_id)
    cur_game = question_obj.game

    try:
        player = game.models.Player.objects.check_is_current(
            cur_game,
            request.user,
        )
        player.refresh_from_db()
    except game.models.Player.DoesNotExist:
        return redirect("game:play", game_id=cur_game.id)

    items = UserItem.objects.filter(user=request.user, is_used=False)
    now = timezone.now()
    if cur_game.start_time > now:
        return redirect("game:waiting", game_id=cur_game.id)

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
        player.save(update_fields=["question_expires_at"])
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
            if player.has_double:
                player.has_double = False
                question_obj.reward *= 2
                messages.info(
                    request,
                    "Ответ <span style='color:lime;'>верный!</span>"
                    f"<span style='color:gold;'>+{question_obj.reward}</span>",
                )

            if player.has_execution:
                if (
                    player.priority
                    == game.models.Player.objects.filter(game=cur_game).count()
                ):
                    player_executed = get_object_or_404(
                        game.models.Player,
                        priority=1,
                        game=cur_game,
                    )
                else:
                    player_executed = get_object_or_404(
                        game.models.Player,
                        priority=player.priority + 1,
                        game=cur_game,
                    )

                player.has_execution = False
                messages.info(
                    request,
                    "Ответ <span style='color:lime;'>верный!</span>"
                    f"<span style='color:gold;'>+{question_obj.reward}</span>"
                    f"<span style='color:gold;'> ну не повезло же </span>"
                    f"<span style='color:gold;'>{player_executed.user.username}</span>",
                )

            player.result += question_obj.reward
        else:
            question_obj.status = game.models.QuestionStatus.WRONG
            if player.has_shield:
                player.has_shield = False
                messages.info(
                    request,
                    "Ответ <span style='color:red;'>неверный!</span> "
                    "<span style='color:green;'>Но щит спас вас!</span>",
                )
            else:
                player.result -= question_obj.reward
                messages.info(
                    request,
                    "Ответ <span style='color:red;'>неверный!</span>"
                    f"<span style='color:gold;'>-{question_obj.reward}</span>",
                )

        player.question_expires_at = None
        player.save(
            update_fields=[
                "result",
                "has_shield",
                "has_double",
                "has_execution",
                "question_expires_at",
            ],
        )
        question_obj.save()

        players_count = game.models.Player.objects.filter(game=cur_game).count()
        cur_game.move = (cur_game.move % players_count) + 1
        check_game_ended(cur_game)
        cur_game.save()

        game.events.answer(
            form.instance,
            game.models.Player.objects.get(
                game=cur_game,
                priority=cur_game.move,
            ).user.username,
        )

        return redirect("game:play", game_id=cur_game.id)

    context = {
        "form": form,
        "question": question_obj,
        "game": cur_game,
        "current_player": player,
        "items": items,
    }
    return render(request, template, context)


@login_required
def waiting(request, game_id: int):
    template = "game/waiting.html"
    cur_game = get_object_or_404(game.models.Game.objects.for_lobby(), pk=game_id)

    if cur_game.is_ended:
        return redirect("game:results", game_id=game_id)

    players = list(cur_game.players.all())
    is_creator = cur_game.creator_id == request.user.pk

    if not is_creator:
        in_game = any(p.user_id == request.user.pk for p in players)
        if not in_game:
            return redirect("game:join", game_id=game_id)

    context = {
        "game": cur_game,
        "players": players,
        "is_creator": is_creator,
    }
    return render(request, template, context)


@login_required
def join_game(request, game_id: int):
    template = "game/join.html"
    cur_game = get_object_or_404(game.models.Game.objects.for_lobby(), pk=game_id)

    if cur_game.is_ended:
        return redirect("game:results", game_id=game_id)

    players = list(cur_game.players.all())

    if any(p.user_id == request.user.pk for p in players):
        return redirect("game:waiting", game_id=game_id)

    if cur_game.creator_id == request.user.pk:
        return redirect("game:waiting", game_id=game_id)

    if cur_game.is_public:
        form = None
    else:
        form = game.forms.JoinGameForm(request.POST or None)

    if request.method == "POST":
        if not cur_game.is_public:
            if not form.is_valid():
                return render(request, template, {"form": form, "game": cur_game})

            if form.cleaned_data["password"] != cur_game.password:
                form.add_error("password", "Неверный пароль")
                return render(request, template, {"form": form, "game": cur_game})

        if len(players) >= cur_game.max_players:
            messages.error(request, "Комната уже заполнена")
        else:
            next_priority = len(players) + 1
            game.models.Player.objects.create(
                game=cur_game,
                user=request.user,
                priority=next_priority,
            )
            updated_players = list(
                game.models.Player.objects.for_game().filter(game=cur_game),
            )
            game.events.player_joined(cur_game, updated_players)
            return redirect("game:waiting", game_id=game_id)

    context = {
        "form": form,
        "game": cur_game,
    }
    return render(request, template, context)


@login_required
def start_game(request, game_id: int):
    if request.method != "POST":
        return redirect("game:waiting", game_id=game_id)

    cur_game = get_object_or_404(
        game.models.Game.objects.only("creator_id", "is_ended"),
        pk=game_id,
    )

    if cur_game.creator_id != request.user.pk:
        return redirect("game:waiting", game_id=game_id)

    if cur_game.is_ended:
        return redirect("game:results", game_id=game_id)

    cur_game.is_started = True
    cur_game.save(update_fields=["is_started"])
    game.events.game_started(cur_game)
    return redirect("game:visit", game_id=game_id)


@login_required
def leave_lobby(request, game_id: int):
    if request.method != "POST":
        return redirect("game:waiting", game_id=game_id)

    cur_game = get_object_or_404(
        game.models.Game.objects.only("creator_id", "is_ended"),
        pk=game_id,
    )

    if cur_game.creator_id != request.user.pk:
        try:
            player = game.models.Player.objects.check_current(request.user, cur_game)
            player.delete()
            updated_players = list(
                game.models.Player.objects.for_game().filter(game=cur_game),
            )
            game.events.player_joined(cur_game, updated_players)
        except game.models.Player.DoesNotExist:
            pass

        return redirect("game:waiting", game_id=game_id)

    if not cur_game.is_ended:
        cur_game.is_ended = True
        cur_game.save()
        game.events.end_game(cur_game)

    return redirect("homepage:main")


@login_required
def visit(request, game_id: int):
    template = "game/visit.html"
    cur_game = get_object_or_404(game.models.Game.objects.for_visit(), pk=game_id)

    is_creator = cur_game.creator_id == request.user.pk

    if not cur_game.is_started:
        return redirect("game:waiting", game_id=game_id)

    if not cur_game.is_public:
        if not (is_creator or request.user.is_staff):
            return HttpResponseNotFound()

    if cur_game.is_ended:
        return redirect("game:results", game_id=game_id)

    players = cur_game.players.all()
    questions = cur_game.questions.all()

    current_player = players.filter(priority=cur_game.move).first()

    context = {
        "game": cur_game,
        "players": players,
        "questions": questions,
        "is_creator": is_creator,
        "status": (f"Ходит: {current_player.user.username}" if current_player else ""),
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

        categories = {}
        i = 1
        while True:
            category_name = request.POST.get(f"q_category_{i}", "").strip()
            question_text = request.POST.get(f"q_question_{i}", "").strip()
            right_answer = request.POST.get(f"q_answer_{i}", "").strip()
            reward_raw = request.POST.get(f"q_reward_{i}", "").strip()

            if not question_text:
                break

            if category_name not in categories:
                categories[category_name] = game.models.QuestionCategory.objects.create(
                    game=new_game,
                    name=category_name or "Без категории",
                )

            try:
                reward = int(reward_raw)
            except ValueError:
                reward = 0

            game.models.Question.objects.create(
                game=new_game,
                category=categories[category_name],
                question=question_text,
                right_answer=right_answer.lower(),
                reward=reward,
            )
            i += 1

        return redirect("game:visit", game_id=new_game.id)

    packs = game.models.Pack.objects.prefetch_related(
        "categories__questions",
    ).all()
    context = {"form": form, "packs": packs}
    return render(request, template, context)


def pack_data(request, pack_id):
    pack = get_object_or_404(
        game.models.Pack.objects.prefetch_related("categories__questions"),
        pk=pack_id,
    )
    data = []
    for category in pack.categories.all():
        for q in category.questions.all():
            data.append(
                {
                    "category": category.name,
                    "question": q.question,
                    "answer": q.right_answer,
                    "reward": q.reward,
                },
            )

    return JsonResponse({"questions": data})


def answer_details(request, question_id):
    template = "game/answer_details.html"
    question = get_object_or_404(
        game.models.Question,
        pk=question_id,
    )

    if question.game.creator != request.user:
        if not question.game.is_public:
            return HttpResponseNotFound()

        if question.status == game.models.QuestionStatus.NOT_ANSWERED:
            return redirect("game:visit", game_id=question.game.id)

    answer = question.answers.first()

    context = {
        "answer": answer,
        "question": question,
    }

    return render(request, template, context)


@login_required
def peek_question(request, item_id, game_id, question_id):
    if request.method != "POST":
        return redirect("game:play", game_id=game_id)

    user_item = get_object_or_404(
        UserItem,
        pk=item_id,
        user=request.user,
        is_used=False,
    )

    if user_item.item.effect != "ring":
        return redirect("game:play", game_id=game_id)

    cur_game = get_object_or_404(
        game.models.Game,
        pk=game_id,
        is_started=True,
        is_ended=False,
    )

    get_object_or_404(game.models.Player, user=request.user, game=cur_game)

    question = get_object_or_404(
        game.models.Question,
        pk=question_id,
        game=cur_game,
        status=game.models.QuestionStatus.NOT_ANSWERED,
    )

    user_item.is_used = True
    user_item.save(update_fields=["is_used"])

    return render(
        request,
        "game/peek_question.html",
        {
            "question": question,
            "game": cur_game,
        },
    )


@login_required
def use_item(request, item_id, game_id, question_id):
    user_item = get_object_or_404(
        UserItem,
        pk=item_id,
        user=request.user,
        is_used=False,
    )
    message = ""

    if user_item.item.effect == "shield":
        cur_game = get_object_or_404(
            game.models.Game,
            pk=game_id,
            is_started=True,
            is_ended=False,
        )
        player = get_object_or_404(game.models.Player, user=request.user, game=cur_game)

        if player.has_shield:
            return JsonResponse({"success": False, "error": "Щит уже активирован!"})

        player.has_shield = True
        player.save(update_fields=["has_shield"])
        message = "Щит активирован!"

    elif user_item.item.effect == "double":
        cur_game = get_object_or_404(
            game.models.Game,
            pk=game_id,
            is_started=True,
            is_ended=False,
        )
        player = get_object_or_404(game.models.Player, user=request.user, game=cur_game)

        if player.has_double:
            return JsonResponse(
                {"success": False, "error": "Удвоение уже активировано!"},
            )

        player.has_double = True
        player.save(update_fields=["has_double"])
        message = "Удвоение активировано!"

    elif user_item.item.effect == "execute":
        question = get_object_or_404(game.models.Question, pk=question_id)
        cur_game = get_object_or_404(
            game.models.Game,
            pk=game_id,
            is_started=True,
            is_ended=False,
        )
        player_executer = get_object_or_404(
            game.models.Player,
            user=request.user,
            game=cur_game,
        )
        players_count = game.models.Player.objects.filter(game=cur_game).count()
        if player_executer.priority == players_count:
            player_executed = get_object_or_404(
                game.models.Player,
                priority=1,
                game=cur_game,
            )
        else:
            player_executed = get_object_or_404(
                game.models.Player,
                priority=player_executer.priority + 1,
                game=cur_game,
            )

        player_executed.result -= question.reward
        player_executed.save(update_fields=["result"])
        player_executer.has_execution = True
        player_executer.save(update_fields=["has_execution"])
        message = "Казнь активирована!"

    user_item.is_used = True
    user_item.save(update_fields=["is_used"])
    return JsonResponse({"success": True, "message": message})
