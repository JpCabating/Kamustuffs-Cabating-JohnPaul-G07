from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction, IntegrityError
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe

from accounts.decorators import role_required
from accounts.models import User
from .forms import ItemForm
from .models import Item, Category


@login_required
@require_safe
def item_list(request):
    items = Item.objects.select_related("owner", "category")

    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")

    if query:
        items = items.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
        )

    if category.isascii() and category.isdigit():
        if len(category) <= 19:
            category_id = int(category)

            if category_id <= 9223372036854775807:
                items = items.filter(category_id=category_id)
            else:
                items = items.none()
        else:
            items = items.none()

    context = {
        "items": items,
        "categories": Category.objects.all(),
        "query": query,
        "selected_category": category,
    }

    return render(request, "items/list.html", context)


@login_required
@require_safe
def item_detail(request, pk):
    item = get_object_or_404(
        Item.objects.select_related("owner", "category"),
        pk=pk
    )

    return render(
        request,
        "items/detail.html",
        {"item": item}
    )


@role_required(User.Role.MEMBER)
@require_http_methods(["GET", "POST"])
def item_create(request):
    if request.method == "POST":
        form = ItemForm(request.POST, request.FILES)

        if form.is_valid():
            try:
                with transaction.atomic():
                    item = form.save(commit=False)
                    item.owner = request.user
                    item.status = Item.Status.AVAILABLE
                    item.save()

                messages.success(
                    request,
                    "Item posted successfully."
                )

                return redirect("items:list")

            except IntegrityError:
                messages.error(
                    request,
                    "Unable to save the item. Please try again."
                )

        else:
            messages.error(
                request,
                "Please correct the errors below."
            )

    else:
        form = ItemForm()

    return render(
        request,
        "items/form.html",
        {"form": form, "title": "Post an Item"}
    )


@role_required(User.Role.MEMBER)
@require_http_methods(["GET", "POST"])
def item_update(request, pk):
    item = get_object_or_404(Item, pk=pk)

    if item.owner_id != request.user.id:
        raise PermissionDenied

    if item.status != Item.Status.AVAILABLE:
        messages.error(
            request,
            "Unavailable items cannot be edited."
        )

        return redirect("items:detail", pk=pk)

    if request.method == "POST":
        try:
            with transaction.atomic():
                item = get_object_or_404(
                    Item.objects.select_for_update(),
                    pk=pk
                )

                if item.owner_id != request.user.id:
                    raise PermissionDenied

                if item.status != Item.Status.AVAILABLE:
                    messages.error(
                        request,
                        "This item is no longer available for editing."
                    )

                    return redirect("items:detail", pk=pk)

                form = ItemForm(
                    request.POST,
                    request.FILES,
                    instance=item
                )

                if form.is_valid():
                    form.save()

                    messages.success(
                        request,
                        "Item updated successfully."
                    )

                    return redirect("items:detail", pk=pk)

                messages.error(
                    request,
                    "Please correct the errors below."
                )

        except IntegrityError:
            messages.error(
                request,
                "Unable to update the item. Please try again."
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
@require_http_methods(["GET", "POST"])
def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk)

    if item.owner_id != request.user.id:
        raise PermissionDenied

    if item.status != Item.Status.AVAILABLE:
        messages.error(
            request,
            "Unavailable items cannot be deleted."
        )

        return redirect("items:detail", pk=pk)

    if request.method == "POST":
        try:
            with transaction.atomic():
                item = get_object_or_404(
                    Item.objects.select_for_update(),
                    pk=pk
                )

                if item.owner_id != request.user.id:
                    raise PermissionDenied

                if item.status != Item.Status.AVAILABLE:
                    messages.error(
                        request,
                        "This item is no longer available for deletion."
                    )

                    return redirect("items:detail", pk=pk)

                item.delete()

        except ProtectedError:
            messages.error(
                request,
                "Items with transaction records cannot be deleted."
            )

            return redirect("items:detail", pk=pk)

        except IntegrityError:
            messages.error(
                request,
                "Unable to delete the item."
            )

            return redirect("items:detail", pk=pk)

        messages.success(
            request,
            "Item deleted successfully."
        )

        return redirect("items:list")

    return render(
        request,
        "items/delete.html",
        {"item": item}
    )