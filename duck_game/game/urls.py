from django.urls import path

import game.views

app_name = "game"

urlpatterns = [
    path("play/<int:game_id>/", game.views.play, name="play"),
    path("answer/<int:questions_id>/", game.views.answer, name="answer"),
    path("visit/<int:game_id>/", game.views.visit, name="visit"),
    path("results/<int:game_id>/", game.views.results, name="results"),
    path("waiting/<int:game_id>/", game.views.waiting, name="waiting"),
]
