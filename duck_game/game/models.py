from django.db import models
from django.shortcuts import get_object_or_404

import user.models


class GameManager(models.Manager):
    def for_play(self):
        question_prefetch = models.Prefetch(
            "questions",
            Question.objects.for_game(),
        )
        players_prefetch = models.Prefetch(
            "players",
            Player.objects.for_game(),
        )
        return (
            self.only(
                "start_time",
                "move",
                "is_started",
                "is_ended",
                "is_public",
                "is_cheat",
            )
            .prefetch_related(question_prefetch)
            .prefetch_related(players_prefetch)
        )

    def for_end(self):
        players_prefetch = models.Prefetch(
            "players",
            Player.objects.for_end(),
        )

        return self.only(
            "is_public",
        ).prefetch_related(players_prefetch)

    def started(self):
        return self.filter(is_started=True, is_public=True, is_ended=False).only(
            "name",
            "start_time",
        )

    def public_lobby(self):
        return (
            self.filter(is_public=True, is_started=False, is_ended=False)
            .only("name", "max_players")
            .annotate(players_count=models.Count("players"))
        )

    def private_lobby(self):
        return (
            self.filter(is_public=False, is_started=False, is_ended=False)
            .only("name", "max_players")
            .annotate(players_count=models.Count("players"))
        )

    def for_lobby(self):
        players_prefetch = models.Prefetch(
            "players",
            Player.objects.for_game(),
        )
        return self.only(
            "name",
            "max_players",
            "creator_id",
            "is_ended",
            "is_public",
            "password",
            "start_time",
        ).prefetch_related(players_prefetch)

    def for_visit(self):
        question_prefetch = models.Prefetch(
            "players",
            Player.objects.for_game(),
        )
        players_prefetch = models.Prefetch(
            "questions",
            Question.objects.for_game(),
        )
        return (
            self.only(
                "name",
                "max_players",
                "creator_id",
                "is_started",
                "is_ended",
                "is_public",
                "start_time",
                "move",
            )
            .prefetch_related(question_prefetch)
            .prefetch_related(players_prefetch)
        )

    def visit(self):
        return self.for_play().filter(is_public=True)

    def current_user_in(self, user):
        game_ids = Player.objects.filter(user=user).values_list("game__id", flat=True)
        return (
            self.filter(is_started=True, is_ended=False)
            .only("name")
            .filter(pk__in=game_ids)
        )


class Game(models.Model):
    objects = GameManager()
    name = models.CharField("название", default="Без названия")
    start_time = models.DateTimeField("время начала")
    creator = models.ForeignKey(
        to=user.models.User,
        on_delete=models.CASCADE,
    )
    move = models.IntegerField("ход", default=1)
    is_started = models.BooleanField("начата", default=False)
    is_ended = models.BooleanField("окончена", default=False)
    is_public = models.BooleanField("публичный", default=False)
    is_cheat = models.BooleanField("читы", default=True)
    max_players = models.IntegerField("макс игроков", default=4)
    password = models.CharField("пароль", blank=True, default="1111")

    class Meta:
        verbose_name = "игра"
        verbose_name_plural = "игры"

    def __str__(self):
        return self.name


class QuestionCategory(models.Model):
    game = models.ForeignKey(
        verbose_name="игра",
        to=Game,
        on_delete=models.CASCADE,
    )
    name = models.CharField("название")

    class Meta:
        verbose_name = "категория вопросов"
        verbose_name_plural = "категории вопросов"

    def __str__(self):
        return self.name


class PlayerManager(models.Manager):
    def for_game(self):
        return (
            self.only(
                "game_id",
                "user__username",
                "user__profile__image",
                "priority",
                "result",
            )
            .select_related(
                "user",
                "user__profile",
            )
            .order_by(
                "priority",
            )
        )

    def check_current(self, user, game):
        query = self.only(
            "question_expires_at",
            "has_shield",
            "result",
        )
        return get_object_or_404(
            query,
            user=user,
            game=game,
        )

    def for_end(self):
        answers_prefetch = models.Prefetch(
            "answers",
            Answer.objects.for_end(),
        )
        return (
            self.only(
                "game_id",
                "user__username",
                "result",
            )
            .select_related(
                "user",
            )
            .prefetch_related(
                answers_prefetch,
            )
        )

    def current_move(self, cur_game):
        return self.filter(
            game=cur_game,
            priority=cur_game.move,
        ).get()

    def check_is_current(self, cur_game, user):
        return self.filter(
            game=cur_game,
            priority=cur_game.move,
            user=user,
        ).get()


class Player(models.Model):
    objects = PlayerManager()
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
    has_shield = models.BooleanField(default=False)
    has_double = models.BooleanField(default=False)
    has_execution = models.BooleanField(default=False)

    class Meta:
        verbose_name = "игрок"
        verbose_name_plural = "игроки"

    def __str__(self):
        return f"{self.user} в {self.game}"


class QuestionStatus(models.IntegerChoices):
    NOT_ANSWERED = 0, "Не отвечен"
    WAITING = 1, "Ожидает ответа"
    WRONG = 2, "Неверный ответ"
    OK = 3, "Верный ответ"


class QuestionManger(models.Manager):
    def for_game(self):
        return (
            self.only(
                "id",
                "category__name",
                "game_id",
                "reward",
                # "question",
                # "right_answer",
                "status",
            )
            .order_by(
                "category",
                "reward",
            )
            .select_related(
                "category",
            )
        )


class Question(models.Model):
    objects = QuestionManger()
    game = models.ForeignKey(
        verbose_name="игра",
        to=Game,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    category = models.ForeignKey(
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

    class Meta:
        verbose_name = "вопрос"
        verbose_name_plural = "вопросы"

    def __str__(self):
        return self.question[:50]


class AnswerManager(models.Manager):
    def for_end(self):
        return self.only(
            "player__id",
            "answer",
            "question__status",
            "question__reward",
        ).select_related(
            "question",
        )


class Answer(models.Model):
    objects = AnswerManager()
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

    class Meta:
        verbose_name = "ответ"
        verbose_name_plural = "ответы"

    def __str__(self):
        return self.answer


class Pack(models.Model):
    name = models.CharField("название")

    class Meta:
        verbose_name = "пак"
        verbose_name_plural = "паки"

    def __str__(self):
        return self.name


class PackCategory(models.Model):
    pack = models.ForeignKey(
        verbose_name="пак",
        to=Pack,
        on_delete=models.CASCADE,
        related_name="categories",
    )
    name = models.CharField("название")

    class Meta:
        verbose_name = "категория пака"
        verbose_name_plural = "категории пака"

    def __str__(self):
        return f"Категория: `{self.name}`, пака: `{self.pack.name}`"


class PackQuestion(models.Model):
    category = models.ForeignKey(
        verbose_name="категория",
        to=PackCategory,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    question = models.CharField("вопрос")
    right_answer = models.CharField("правильный ответ")
    reward = models.IntegerField("награда", default=100)

    class Meta:
        verbose_name = "вопрос пака"
        verbose_name_plural = "вопросы пака"
        ordering = ["category", "reward"]
