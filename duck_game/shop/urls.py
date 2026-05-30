from django.urls import path
import shop.views

app_name = "shop"

urlpatterns = [
    path("", shop.views.shop, name="shop"),
    path("buy/<int:item_id>/", shop.views.buy_item, name="buy_item"),
]
