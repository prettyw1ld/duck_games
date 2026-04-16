from django_eventstream import send_event


def answer(answer, new_player_name):
    channel = "game-" + str(answer.question.game.pk)
    event_type = "answer"
    data = {
        "question": answer.question.pk,
        "player": answer.player.pk,
        "answer": answer.answer,
        "status": answer.question.status,
        "result_update": {
            "player": answer.player.pk,
            "new_result": answer.player.result,
        },
        "move_update": {
            "player_name": new_player_name,
        },
    }
    send_event(
        channel,
        event_type,
        data,
    )


def question_status(question):
    channel = "game-" + str(question.game.pk)
    event_type = "question_status"
    data = {
        "question": question.pk,
        "status": question.status,
    }
    send_event(
        channel,
        event_type,
        data,
    )


def change_move(player):
    channel = "game-" + str(player.game.pk)
    event_type = "change_move"
    data = {
        "player_name": player.user.username,
    }
    send_event(
        channel,
        event_type,
        data,
    )


def end_game(game):
    channel = "game-" + str(game.pk)
    event_type = "end_game"
    data = {}
    send_event(
        channel,
        event_type,
        data,
    )


def player_joined(game, players):
    channel = "game-" + str(game.pk)
    event_type = "player_joined"
    data = {
        "players": [
            {"username": p.user.username, "id": p.pk}
            for p in players
        ],
        "count": len(players),
    }
    send_event(channel, event_type, data)


def game_started(game):
    channel = "game-" + str(game.pk)
    event_type = "game_started"
    data = {}
    send_event(channel, event_type, data)
