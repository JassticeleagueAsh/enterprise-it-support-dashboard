from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render

from .forms import TicketForm, TicketUpdateForm
from .models import Ticket


@login_required
def dashboard(request):
    all_tickets = Ticket.objects.all()

    for ticket in all_tickets:
        if ticket.should_auto_escalate() and ticket.status != "Escalated":
            ticket.save()

    tickets = Ticket.objects.all().order_by("-created_at")

    search_query = request.GET.get("search")
    if search_query:
        tickets = tickets.filter(
            title__icontains=search_query
        ) | tickets.filter(
            user_name__icontains=search_query
        )

    status_filter = request.GET.get("status")
    if status_filter:
        tickets = tickets.filter(status=status_filter)

    open_count = Ticket.objects.filter(status="Open").count()
    in_progress_count = Ticket.objects.filter(
        status="In Progress"
    ).count()
    resolved_count = Ticket.objects.filter(status="Resolved").count()
    escalated_count = Ticket.objects.filter(status="Escalated").count()

    category_labels = []
    category_data = []

    for category, _ in Ticket.CATEGORY_CHOICES:
        category_labels.append(category)
        category_data.append(Ticket.objects.filter(category=category).count())

    agent_labels = []
    agent_data = []

    agents = {}
    for ticket in Ticket.objects.exclude(assigned_to=None):
        username = ticket.assigned_to.username
        agents[username] = agents.get(username, 0) + 1

    for username, count in agents.items():
        agent_labels.append(username)
        agent_data.append(count)

    context = {
        "tickets": tickets,
        "total": tickets.count(),
        "open": open_count,
        "in_progress": in_progress_count,
        "resolved": resolved_count,
        "escalated": escalated_count,
        "status_labels": ["Open", "In Progress", "Resolved", "Escalated"],
        "status_data": [
            open_count,
            in_progress_count,
            resolved_count,
            escalated_count,
        ],
        "category_labels": category_labels,
        "category_data": category_data,
        "agent_labels": agent_labels,
        "agent_data": agent_data,
    }

    return render(request, "tickets/dashboard.html", context)


@login_required
def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    return render(
        request,
        "tickets/ticket_detail.html",
        {"ticket": ticket},
    )


@login_required
def create_ticket(request):
    form = TicketForm(request.POST or None)

    if form.is_valid():
        ticket = form.save(commit=False)
        ticket.status = "Open"
        ticket.save()

        send_mail(
            subject=f"New IT Support Ticket: {ticket.title}",
            message=(
                "A new IT support ticket has been created.\n\n"
                f"User: {ticket.user_name}\n"
                f"Location: {ticket.user_location}\n"
                f"Category: {ticket.category}\n"
                f"Priority: {ticket.priority}\n"
                f"Assigned To: {ticket.assigned_to}\n"
                f"SLA Due: {ticket.sla_due}\n"
                f"Status: {ticket.status}\n\n"
                "Issue Description:\n"
                f"{ticket.description}\n"
            ),
            from_email=None,
            recipient_list=["it-support@example.com"],
            fail_silently=False,
        )

        return redirect("dashboard")

    return render(
        request,
        "tickets/create_ticket.html",
        {"form": form},
    )


@login_required
def update_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    form = TicketUpdateForm(request.POST or None, instance=ticket)

    if form.is_valid():
        updated_ticket = form.save(commit=False)

        if updated_ticket.status == "Resolved":
            updated_ticket.resolved_by = request.user

        updated_ticket.save()

        return redirect("ticket_detail", ticket_id=ticket.id)

    return render(
        request,
        "tickets/update_ticket.html",
        {"form": form, "ticket": ticket},
    )


@login_required
def generate_ai_recommendation(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    ticket.ai_recommendation = ticket.generate_ai_recommendation()
    ticket.save()

    return redirect("ticket_detail", ticket_id=ticket.id)