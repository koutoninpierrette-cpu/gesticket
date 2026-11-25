from django.db import models
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class Priorite(models.Model):
    nom = models.CharField(max_length=50, unique=True)
    delai_sla_heures = models.PositiveIntegerField(
        help_text="Délai maximal de traitement, en heures"
    )

    class Meta:
        ordering = ["delai_sla_heures"]

    def __str__(self):
        return f"{self.nom} ({self.delai_sla_heures} h)"


class Ticket(models.Model):
    NOUVEAU = "nouveau"
    ASSIGNE = "assigne"
    EN_COURS = "en_cours"
    RESOLU = "resolu"
    CLOTURE = "cloture"
    STATUTS = [
        (NOUVEAU, "Nouveau"),
        (ASSIGNE, "Assigné"),
        (EN_COURS, "En cours"),
        (RESOLU, "Résolu"),
        (CLOTURE, "Clôturé"),
    ]

    titre = models.CharField(max_length=200)
    description = models.TextField()
    statut = models.CharField(max_length=20, choices=STATUTS, default=NOUVEAU)
    priorite = models.ForeignKey(Priorite, on_delete=models.PROTECT)
    createur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tickets_crees",
    )
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tickets_assignes",
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_cloture = models.DateTimeField(null=True, blank=True)
    echeance_sla = models.DateTimeField(editable=False)

    class Meta:
        ordering = ["-date_creation"]

    def __str__(self):
        return f"#{self.pk} - {self.titre}"

    def save(self, *args, **kwargs):
        if not self.echeance_sla:
            delai = timedelta(hours=self.priorite.delai_sla_heures)
            self.echeance_sla = timezone.now() + delai
        super().save(*args, **kwargs)

    @property
    def en_retard(self):
        if self.statut in (self.RESOLU, self.CLOTURE):
            return False
        return timezone.now() > self.echeance_sla


class Intervention(models.Model):
    ticket = models.ForeignKey(
        Ticket, on_delete=models.CASCADE, related_name="interventions"
    )
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    description = models.TextField()
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date"]

    def __str__(self):
        return f"Intervention sur {self.ticket} le {self.date:%d/%m/%Y %H:%M}"


class Commentaire(models.Model):
    ticket = models.ForeignKey(
        Ticket, on_delete=models.CASCADE, related_name="commentaires"
    )
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    contenu = models.TextField()
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date"]

    def __str__(self):
        return f"Commentaire de {self.auteur} sur {self.ticket}"


class Historique(models.Model):
    ticket = models.ForeignKey(
        Ticket, on_delete=models.CASCADE, related_name="historique"
    )
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    action = models.CharField(max_length=100)
    ancienne_valeur = models.CharField(max_length=100, blank=True)
    nouvelle_valeur = models.CharField(max_length=100, blank=True)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]
        verbose_name_plural = "historiques"

    def __str__(self):
        return f"{self.action} - {self.ticket}"

# Create your models here.
