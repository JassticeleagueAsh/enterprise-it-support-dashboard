from django.contrib import admin
from .models import Ticket


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "user_name",
        "user_location",
        "category",
        "priority",
        "status",
        "assigned_to",
        "resolved_by",
        "sla_due",
        "created_at",
    )
    list_filter = (
        "status",
        "priority",
        "category",
        "user_location",
        "assigned_to",
    )
    search_fields = ("title", "user_name", "description")
    readonly_fields = ("created_at", "updated_at", "resolved_at")