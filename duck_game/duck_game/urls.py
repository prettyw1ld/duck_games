from django.contrib import admin
from django.urls import include, path

import game.urls
import homepage.urls
import user.urls

urlpatterns = [
    path("users/", include(user.urls)),
    path("admin/", admin.site.urls),
    path("", include(homepage.urls)),
    path("game/", include(game.urls)),
]
