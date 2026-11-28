from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from accounts.decorators import role_required

from accounts.models import User
from .forms import ItemForm
from .models import Item, Category


@login_required
def item_list(request):
    items = Item.objects.select_related("owner", "category")

    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")

    if query:
        items = items.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
        )

    if category.isdigit():
        items = items.filter(category_id=category)

    context = {
        "items": items,
        "categories": Category.objects.all(),
        "query": query,
        "selected_category": category,
    }

    return render(request, "items/list.html", context)


@login_required
def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)

    return render(
        request,
        "items/detail.html",
        {"item": item}
    )


@role_required(User.Role.MEMBER)
def item_create(request):
    if request.user.role != User.Role.MEMBER:
        raise PermissionDenied

    if request.method == "POST":
        form = ItemForm(request.POST, request.FILES)

        if form.is_valid():
            item = form.save(commit=False)
            item.owner = request.user
            item.save()

            messages.success(
                request, "Item posted successfully."
            )

            return redirect("items:list")
    else:
        form = ItemForm()

    return render(
        request,
        "items/form.html",
        {"form": form, "title": "Post an Item"}
    )


@role_required(User.Role.MEMBER)
def item_update(request, pk):
    item = get_object_or_404(Item, pk=pk)

    if (
        item.owner != request.user
        or request.user.role != User.Role.MEMBER
    ):
        raise PermissionDenied

    if item.status != Item.Status.AVAILABLE:
        messages.error(
            request, "Unavailable items cannot be edited."
        )
        return redirect("items:detail", pk=pk)

    if request.method == "POST":
        form = ItemForm(
            request.POST,
            request.FILES,
            instance=item
        )

        if form.is_valid():
            form.save()

            messages.success(
                request, "Item updated successfully."
            )

            return redirect("items:detail", pk=pk)
    else:
        form = ItemForm(instance=item)

    return render(
        request,
        "items/form.html",
        {"form": form, "title": "Edit Item"}
    )


@role_required(User.Role.MEMBER)
def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk)

    if (
        item.owner != request.user
        or request.user.role != User.Role.MEMBER
    ):
        raise PermissionDenied

    if item.status != Item.Status.AVAILABLE:
        messages.error(
            request, "Unavailable items cannot be deleted."
        )
        return redirect("items:detail", pk=pk)

    if request.method == "POST":
        try:
            item.delete()
        except ProtectedError:
            messages.error(
                request,
                "Items with transaction records cannot be deleted."
            )
            return redirect("items:detail", pk=pk)

        messages.success(
            request, "Item deleted successfully."
        )

        return redirect("items:list")

    return render(
        request,
        "items/delete.html",
        {"item": item}
    )