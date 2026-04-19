from django.conf import settings
from django.conf.urls.static import static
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
    path("shop/", include("shop.urls")),
]

if settings.DEBUG:
    from debug_toolbar.toolbar import debug_toolbar_urls

    urlpatterns += debug_toolbar_urls()

urlpatterns += static(
    settings.CACHE_URL,
    document_root=settings.CACHE_ROOT,
)

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT,
)
