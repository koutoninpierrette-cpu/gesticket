from django.shortcuts import render

# Create your views here.
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import AssignForm, CommentForm, PriorityForm, StatusForm, TicketCreateForm
from .models import Ticket
from .services import workflow


def visible_tickets(user):
    """Les tickets que cet utilisateur a le droit de voir."""
    qs = Ticket.objects.select_related("client", "agent", "category")
    if user.is_supervisor:
        return qs
    if user.is_agent:
        return qs.filter(agent=user)
    return qs.filter(client=user)


def get_ticket(user, pk):
    ticket = visible_tickets(user).filter(pk=pk).first()
    if ticket is None:
        raise Http404("Ticket introuvable.")
    return ticket


def run_action(request, ticket, action, success_message):
    """Exécute une action métier et affiche le résultat."""
    try:
        action()
        messages.success(request, success_message)
    except (PermissionDenied, ValidationError) as exc:
        messages.error(request, str(exc) or "Action non autorisée.")
    return redirect("tickets:detail", pk=ticket.pk)


@login_required
def ticket_list(request):
    tickets = visible_tickets(request.user)
    return render(request, "tickets/ticket_list.html", {"tickets": tickets})


@login_required
def ticket_create(request):
    if request.method == "POST":
        form = TicketCreateForm(request.POST)
        if form.is_valid():
            ticket = workflow.create_ticket(client=request.user, **form.cleaned_data)
            messages.success(request, f"Ticket {ticket.reference} créé.")
            return redirect("tickets:detail", pk=ticket.pk)
    else:
        form = TicketCreateForm()
    return render(request, "tickets/ticket_form.html", {"form": form})


@login_required
def ticket_detail(request, pk):
    ticket = get_ticket(request.user, pk)
    user = request.user
    history = ticket.interventions.select_related("author")
    if user.is_client:
        history = history.filter(is_internal=False)
    transitions = workflow.allowed_transitions(ticket, user)
    context = {
        "ticket": ticket,
        "history": history,
        "comment_form": CommentForm(),
        "status_form": StatusForm(choices=transitions) if transitions else None,
        "assign_form": AssignForm(initial={"agent": ticket.agent})
        if user.is_supervisor and ticket.is_open else None,
        "priority_form": PriorityForm(initial={"priority": ticket.priority})
        if not user.is_client and ticket.is_open else None,
    }
    return render(request, "tickets/ticket_detail.html", context)


@login_required
@require_POST
def ticket_comment(request, pk):
    ticket = get_ticket(request.user, pk)
    form = CommentForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Le message est vide.")
        return redirect("tickets:detail", pk=pk)
    d = form.cleaned_data
    return run_action(request, ticket,
                      lambda: workflow.add_comment(ticket, request.user, d["text"], d["internal"]),
                      "Message ajouté.")


@login_required
@require_POST
def ticket_status(request, pk):
    ticket = get_ticket(request.user, pk)
    form = StatusForm(request.POST, choices=workflow.allowed_transitions(ticket, request.user))
    if not form.is_valid():
        messages.error(request, "Ce changement de statut n'est pas autorisé.")
        return redirect("tickets:detail", pk=pk)
    d = form.cleaned_data
    return run_action(request, ticket,
                      lambda: workflow.change_status(ticket, d["status"], request.user, d["comment"]),
                      "Statut mis à jour.")


@login_required
@require_POST
def ticket_assign(request, pk):
    ticket = get_ticket(request.user, pk)
    form = AssignForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Choisissez un agent.")
        return redirect("tickets:detail", pk=pk)
    agent = form.cleaned_data["agent"]
    return run_action(request, ticket, lambda: workflow.assign(ticket, agent, request.user),
                      f"Ticket attribué à {agent}.")


@login_required
@require_POST
def ticket_priority(request, pk):
    ticket = get_ticket(request.user, pk)
    form = PriorityForm(request.POST)
    if not form.is_valid():
        return redirect("tickets:detail", pk=pk)
    d = form.cleaned_data
    return run_action(request, ticket,
                      lambda: workflow.change_priority(ticket, d["priority"], request.user, d["comment"]),
                      "Priorité modifiée, échéances recalculées.")