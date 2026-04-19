import django.contrib.admin
import django.contrib.auth.admin
import django.contrib.auth.models

import user.models


class ProfileInline(django.contrib.admin.StackedInline):
    model = user.models.Profile
    can_delete = False
    fk_name = "user"


class CustomUserAdmin(django.contrib.auth.admin.UserAdmin):
    inlines = (ProfileInline,)

    def get_inline_instances(self, request, obj=None):
        if not obj:
            return []

        return super().get_inline_instances(request, obj)


django.contrib.admin.site.unregister(django.contrib.auth.models.User)
django.contrib.admin.site.register(django.contrib.auth.models.User, CustomUserAdmin)
