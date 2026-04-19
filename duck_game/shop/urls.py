from django.urls import path

import shop.views

app_name = "shop"

urlpatterns = [
    path("", shop.views.shop, name="shop"),
]