from django import forms
from .models import Ticket


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = [
            "title",
            "user_name",
            "user_location",
            "category",
            "priority",
            "description",
        ]


class TicketUpdateForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = [
            "status",
            "assigned_to",
            "root_cause",
            "resolution_steps",
            "escalation_notes",
            "preventative_action",
        ]