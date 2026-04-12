from django.db import models

import user.models


class Game(models.Model):
    start_time = models.DateTimeField("время начала")
    creator = models.ForeignKey(
        to=user.models.User,
        on_delete=models.CASCADE,
    )
    move = models.IntegerField("ход", default=1)
    is_ended = models.BooleanField("окончена", default=False)
    is_public = models.BooleanField("публичный", default=False)
    is_cheat = models.BooleanField("читы", default=True)
    max_players = models.IntegerField("макс игроков", default=4)
    password = models.CharField("пароль", blank=True, default="1111")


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
        related_name="players",
    )
    user = models.ForeignKey(
        verbose_name="организатор",
        to=user.models.User,
        on_delete=models.CASCADE,
    )
    priority = models.IntegerField("очередь", default=1)
    result = models.IntegerField("результат", default=0)
    question_expires_at = models.DateTimeField(
        "Не сможет отвечать",
        null=True,
        blank=True,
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
        related_name="questions",
    )
    reward = models.IntegerField("награда", default=0)
    question = models.CharField("вопрос")
    right_answer = models.CharField("правильный ответ")
    status = models.IntegerField(
        "статус",
        choices=QuestionStatus,
        default=QuestionStatus.NOT_ANSWERED,
    )


class Answer(models.Model):
    answer = models.CharField("ответ")
    player = models.ForeignKey(
        verbose_name="игрок",
        to=Player,
        on_delete=models.CASCADE,
        related_name="answers",
    )
    question = models.ForeignKey(
        verbose_name="вопрос",
        to=Question,
        on_delete=models.CASCADE,
        null=True,
        related_name="answers",
    )
