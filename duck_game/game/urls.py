from django.urls import path

import game.views

app_name = "game"

urlpatterns = [
    path("play/<int:game_id>/", game.views.play, name="play"),
    path("visit/<int:game_id>/", game.views.visit, name="visit"),
    path("results/<int:game_id>/", game.views.results, name="results"),
]
