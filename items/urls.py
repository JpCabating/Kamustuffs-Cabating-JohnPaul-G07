from django.urls import path
from . import views

app_name = "items"

urlpatterns = [
    path("", views.item_list, name="list"),
    path("create/", views.item_create, name="create"),
    path("<int:pk>/", views.item_detail, name="detail"),
    path("<int:pk>/edit/", views.item_update, name="update"),
    path("<int:pk>/delete/", views.item_delete, name="delete"),
]