from django.contrib import admin

import game.models


@admin.register(game.models.Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = (
        game.models.Player.result.field.name,
        game.models.Player.priority.field.name,
    )

    exclude = (game.models.Player.question_expires_at.field.name,)


class PlayerInline(admin.StackedInline):
    model = game.models.Player
    extra = 0


class QuestionCategoryInline(admin.StackedInline):
    model = game.models.QuestionCategory
    extra = 0


class QuestionInline(admin.StackedInline):
    model = game.models.Question
    extra = 0


@admin.register(game.models.Game)
class GameAdmin(admin.ModelAdmin):
    list_display = (
        game.models.Game.name.field.name,
        game.models.Game.start_time.field.name,
        game.models.Game.creator.field.name,
        game.models.Game.is_ended.field.name,
        game.models.Game.is_cheat.field.name,
        game.models.Game.is_public.field.name,
    )

    inlines = (PlayerInline, QuestionCategoryInline)


@admin.register(game.models.Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        game.models.Question.question.field.name,
        game.models.Question.reward.field.name,
        game.models.Question.status.field.name,
    )


@admin.register(game.models.QuestionCategory)
class QuestionCategoryAdmin(admin.ModelAdmin):
    list_display = (game.models.QuestionCategory.name.field.name,)

    inlines = (QuestionInline,)


class PackQuestionInline(admin.TabularInline):
    model = game.models.PackQuestion
    extra = 1


class PackCategoryInline(admin.StackedInline):
    model = game.models.PackCategory
    extra = 1


@admin.register(game.models.Pack)
class PackAdmin(admin.ModelAdmin):
    list_display = (game.models.Pack.name.field.name,)
    inlines = (PackCategoryInline,)


@admin.register(game.models.PackCategory)
class PackCategoryAdmin(admin.ModelAdmin):
    list_display = (
        game.models.PackCategory.name.field.name,
        game.models.PackCategory.pack.field.name,
    )
    inlines = (PackQuestionInline,)
