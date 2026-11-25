from django.contrib import admin
from django.contrib import admin

from .models import Commentaire, Historique, Intervention, Priorite, Ticket


class InterventionInline(admin.TabularInline):
    model = Intervention
    extra = 0


class CommentaireInline(admin.TabularInline):
    model = Commentaire
    extra = 0


@admin.register(Priorite)
class PrioriteAdmin(admin.ModelAdmin):
    list_display = ("nom", "delai_sla_heures")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "titre", "statut", "priorite", "responsable", "echeance_sla")
    list_filter = ("statut", "priorite")
    search_fields = ("titre", "description")
    inlines = [InterventionInline, CommentaireInline]


@admin.register(Historique)
class HistoriqueAdmin(admin.ModelAdmin):
    list_display = ("ticket", "action", "ancienne_valeur", "nouvelle_valeur", "auteur", "date")
    list_filter = ("action",)

# Register your models here.
