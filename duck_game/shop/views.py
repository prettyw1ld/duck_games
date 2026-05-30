from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from shop.models import Item, UserItem


@login_required
def shop(request):
    items = Item.objects.all()
    return render(request, "shop/shop.html", {"items": items})


@login_required
def buy_item(request, item_id):
    if request.method != "POST":
        return redirect("shop:shop")

    item = get_object_or_404(Item, pk=item_id)
    profile = request.user.profile

    user_items_count = (
        UserItem.objects.filter(user=request.user, is_used=False)
        .select_related("item")
        .filter(item__effect=item.effect)
        .count()
    )
    if user_items_count == 1:
        messages.error(
            request,
            "У вас уже есть неиспользованный предмет. "
            + "Используйте его, прежде чем покупать новый.",
        )
        return redirect("shop:shop")

    if profile.balance < item.price:
        messages.error(request, "Недостаточно средств")
        return redirect("shop:shop")

    profile.balance -= item.price
    profile.save(update_fields=["balance"])
    UserItem.objects.create(user=request.user, item=item)

    messages.success(request, f"Вы купили «{item.name}»!")
    return redirect("shop:shop")
