from django.urls import path

from .views import (
    create_ticket,
    dashboard,
    generate_ai_recommendation,
    ticket_detail,
    update_ticket,
)

urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("create/", create_ticket, name="create_ticket"),
    path("ticket/<int:ticket_id>/", ticket_detail, name="ticket_detail"),
    path("ticket/<int:ticket_id>/update/", update_ticket, name="update_ticket"),
    path(
        "ticket/<int:ticket_id>/ai/",
        generate_ai_recommendation,
        name="generate_ai_recommendation",
    ),
]