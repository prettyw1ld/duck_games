from django.urls import include, path
import django_eventstream

import game.views

app_name = "game"

urlpatterns = [
    path(
        "events/<int:game_id>/",
        include(django_eventstream.urls),
        {"format-channels": ["game-{game_id}"]},
    ),
    path("play/<int:game_id>/", game.views.play, name="play"),
    path("answer/<int:questions_id>/", game.views.answer, name="answer"),
    path(
        "answer_details/<int:question_id>/",
        game.views.answer_details,
        name="answer_details",
    ),
    path("visit/<int:game_id>/", game.views.visit, name="visit"),
    path("results/<int:game_id>/", game.views.results, name="results"),
    path("waiting/<int:game_id>/", game.views.waiting, name="waiting"),
    path("create/", game.views.create_game, name="create"),
]
