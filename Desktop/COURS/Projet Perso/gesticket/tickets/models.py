from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Priority(models.TextChoices):
    CRITICAL = "CRITICAL", "Critique"
    HIGH = "HIGH", "Haute"
    MEDIUM = "MEDIUM", "Moyenne"
    LOW = "LOW", "Basse"


class Level(models.TextChoices):
    HIGH = "HIGH", "Élevé"
    MEDIUM = "MEDIUM", "Moyen"
    LOW = "LOW", "Faible"


# (impact, urgence) -> priorité
PRIORITY_MATRIX = {
    ("HIGH", "HIGH"): Priority.CRITICAL,
    ("HIGH", "MEDIUM"): Priority.HIGH,
    ("MEDIUM", "HIGH"): Priority.HIGH,
    ("HIGH", "LOW"): Priority.MEDIUM,
    ("MEDIUM", "MEDIUM"): Priority.MEDIUM,
    ("LOW", "HIGH"): Priority.MEDIUM,
    ("MEDIUM", "LOW"): Priority.LOW,
    ("LOW", "MEDIUM"): Priority.LOW,
    ("LOW", "LOW"): Priority.LOW,
}

# Délais par défaut en heures : (première réponse, résolution)
DEFAULT_SLA_HOURS = {
    Priority.CRITICAL: (1, 4),
    Priority.HIGH: (4, 24),
    Priority.MEDIUM: (8, 72),
    Priority.LOW: (24, 120),
}


def compute_priority(impact, urgency):
    return PRIORITY_MATRIX.get((impact, urgency), Priority.MEDIUM)


class Category(models.Model):
    name = models.CharField("libellé", max_length=100, unique=True)
    description = models.TextField(blank=True)
    agents = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="categories",
        limit_choices_to={"role": "AGENT"},
    )

    class Meta:
        verbose_name = "catégorie"
        ordering = ["name"]

    def __str__(self):
        return self.name


class SLAPolicy(models.Model):
    priority = models.CharField("priorité", max_length=10, choices=Priority.choices, unique=True)
    response_hours = models.PositiveIntegerField("délai de 1re réponse (h)")
    resolution_hours = models.PositiveIntegerField("délai de résolution (h)")

    class Meta:
        verbose_name = "politique SLA"
        verbose_name_plural = "politiques SLA"

    def __str__(self):
        return f"{self.get_priority_display()} : {self.response_hours} h / {self.resolution_hours} h"

    @classmethod
    def hours_for(cls, priority):
        policy = cls.objects.filter(priority=priority).first()
        if policy:
            return policy.response_hours, policy.resolution_hours
        return DEFAULT_SLA_HOURS[priority]


class Ticket(models.Model):
    class Status(models.TextChoices):
        NEW = "NEW", "Nouveau"
        ASSIGNED = "ASSIGNED", "Assigné"
        IN_PROGRESS = "IN_PROGRESS", "En cours"
        WAITING = "WAITING", "En attente client"
        RESOLVED = "RESOLVED", "Résolu"
        CLOSED = "CLOSED", "Fermé"

    OPEN_STATUSES = [Status.NEW, Status.ASSIGNED, Status.IN_PROGRESS, Status.WAITING]

    reference = models.CharField("référence", max_length=20, unique=True, editable=False)
    title = models.CharField("objet", max_length=200)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.PROTECT, verbose_name="catégorie")
    impact = models.CharField(max_length=10, choices=Level.choices, default=Level.MEDIUM)
    urgency = models.CharField("urgence", max_length=10, choices=Level.choices, default=Level.MEDIUM)
    priority = models.CharField("priorité", max_length=10, choices=Priority.choices, blank=True)
    status = models.CharField("statut", max_length=15, choices=Status.choices, default=Status.NEW)

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="tickets_created"
    )
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="tickets_assigned",
    )

    created_at = models.DateTimeField("créé le", default=timezone.now, editable=False)
    updated_at = models.DateTimeField(auto_now=True)
    first_response_at = models.DateTimeField("première réponse", null=True, blank=True)
    resolved_at = models.DateTimeField("résolu le", null=True, blank=True)
    closed_at = models.DateTimeField("fermé le", null=True, blank=True)

    # SLA
    response_due = models.DateTimeField("échéance de réponse", null=True, blank=True)
    resolution_due = models.DateTimeField("échéance de résolution", null=True, blank=True)
    paused_at = models.DateTimeField(null=True, blank=True)
    total_paused = models.DurationField(default=timedelta)
    sla_at_risk_notified = models.BooleanField(default=False)
    sla_breach_notified = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference} – {self.title}"

    def save(self, *args, **kwargs):
        if not self.priority:
            self.priority = compute_priority(self.impact, self.urgency)
        if not self.response_due or not self.resolution_due:
            self.apply_sla()
        super().save(*args, **kwargs)
        if not self.reference:
            self.reference = f"TCK-{self.created_at:%Y}-{self.pk:05d}"
            super().save(update_fields=["reference"])

    def apply_sla(self):
        response_h, resolution_h = SLAPolicy.hours_for(self.priority)
        start = self.created_at + self.total_paused
        self.response_due = start + timedelta(hours=response_h)
        self.resolution_due = start + timedelta(hours=resolution_h)

    # ----- Indicateurs SLA -----

    @property
    def is_open(self):
        return self.status in self.OPEN_STATUSES

    @property
    def is_paused(self):
        return self.paused_at is not None

    def _effective_now(self):
        if self.resolved_at:
            return self.resolved_at
        return self.paused_at or timezone.now()

    @property
    def sla_consumed(self):
        """Part du délai de résolution déjà consommée (0.5 = 50 %)."""
        total = (self.resolution_due - self.created_at - self.total_paused).total_seconds()
        if total <= 0:
            return 1.0
        elapsed = (self._effective_now() - self.created_at - self.total_paused).total_seconds()
        return max(0.0, elapsed / total)

    @property
    def sla_state(self):
        """'met' (respecté), 'breached' (dépassé), 'at_risk' (à risque) ou 'ok'."""
        if self.resolved_at:
            return "met" if self.resolved_at <= self.resolution_due else "breached"
        if self.sla_consumed >= 1:
            return "breached"
        if self.sla_consumed >= 0.75:
            return "at_risk"
        return "ok"

    @property
    def time_remaining(self):
        return self.resolution_due - self._effective_now()


class Intervention(models.Model):
    class Action(models.TextChoices):
        CREATED = "CREATED", "Création"
        ASSIGNED = "ASSIGNED", "Attribution"
        STATUS = "STATUS", "Changement de statut"
        PRIORITY = "PRIORITY", "Changement de priorité"
        COMMENT = "COMMENT", "Commentaire"
        SLA_AT_RISK = "SLA_AT_RISK", "SLA à risque"
        SLA_BREACH = "SLA_BREACH", "SLA dépassé"

    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="interventions")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=15, choices=Action.choices)
    old_value = models.CharField("ancienne valeur", max_length=100, blank=True)
    new_value = models.CharField("nouvelle valeur", max_length=100, blank=True)
    comment = models.TextField("commentaire", blank=True)
    is_internal = models.BooleanField("note interne", default=False)
    created_at = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        ordering = ["created_at"]
        verbose_name = "intervention"

    def __str__(self):
        return f"{self.ticket.reference} – {self.get_action_display()}"

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValidationError("L'historique ne peut pas être modifié.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("L'historique ne peut pas être supprimé.")