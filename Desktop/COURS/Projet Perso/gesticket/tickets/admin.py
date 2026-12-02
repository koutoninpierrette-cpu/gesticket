from django.contrib import admin

# Register your models here.

from django.contrib import admin

from .models import Category, Intervention, SLAPolicy, Ticket


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    filter_horizontal = ("agents",)


@admin.register(SLAPolicy)
class SLAPolicyAdmin(admin.ModelAdmin):
    list_display = ("priority", "response_hours", "resolution_hours")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("reference", "title", "priority", "status", "client", "agent", "resolution_due")
    list_filter = ("status", "priority", "category")
    search_fields = ("reference", "title")
    readonly_fields = ("reference", "priority", "created_at", "response_due", "resolution_due")


@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ("ticket", "action", "author", "created_at")

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
