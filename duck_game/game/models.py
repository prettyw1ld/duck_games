from django.db import models

import user.models


class Game(models.Model):
    start_time = models.DateTimeField("время начала")
    creator = models.ForeignKey(
        to=user.models.User,
        on_delete=models.CASCADE,
    )
    is_ended = models.BooleanField("окончена")
    is_public = models.BooleanField("публичный")
    is_cheat = models.BooleanField("читы")


class QuestionCategory(models.Model):
    game = models.ForeignKey(
        verbose_name="игра",
        to=Game,
        on_delete=models.CASCADE,
    )
    name = models.CharField("название")


class Player(models.Model):
    game = models.ForeignKey(
        verbose_name="игра",
        to=Game,
        on_delete=models.CASCADE,
    )
    creator = models.ForeignKey(
        verbose_name="организатор",
        to=user.models.User,
        on_delete=models.CASCADE,
    )
    priority = models.IntegerField("очередь")
    result = models.IntegerField("результат")


class Answer(models.Model):
    answer = models.CharField("ответ")
    player = models.ForeignKey(
        verbose_name="игрок",
        to=Player,
        on_delete=models.CASCADE,
    )


class QuestionStatus(models.IntegerChoices):
    NOT_ANSWERED = 0, "Не отвечен"
    WAITING = 1, "Ожидает ответа"
    WRONG = 2, "Неверный ответ"
    OK = 3, "Верный ответ"


class Question(models.Model):
    game = models.ForeignKey(
        verbose_name="игра",
        to=Game,
        on_delete=models.CASCADE,
    )
    catrgory = models.ForeignKey(
        verbose_name="категория",
        to=QuestionCategory,
        on_delete=models.CASCADE,
    )
    reward = models.IntegerField("награда")
    question = models.CharField("вопрос")
    right_answer = models.CharField("правильный ответ")
    status = models.IntegerField("статус", choices=QuestionStatus)
    answer = models.ForeignKey(
        verbose_name="ответ",
        to=Answer,
        on_delete=models.CASCADE,
        blank=True,
    )
