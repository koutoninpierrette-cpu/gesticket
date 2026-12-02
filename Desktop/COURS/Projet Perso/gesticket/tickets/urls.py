from django.urls import path

from . import views

app_name = "tickets"

urlpatterns = [
    path("", views.ticket_list, name="list"),
    path("nouveau/", views.ticket_create, name="create"),
    path("<int:pk>/", views.ticket_detail, name="detail"),
    path("<int:pk>/commenter/", views.ticket_comment, name="comment"),
    path("<int:pk>/statut/", views.ticket_status, name="status"),
    path("<int:pk>/attribuer/", views.ticket_assign, name="assign"),
    path("<int:pk>/priorite/", views.ticket_priority, name="priority"),
]