from django.contrib import admin
from .models import SupportCategory, SupportTicket, SupportComment, SupportAttachment

admin.site.register(SupportCategory)

@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ("title", "tenant", "created_by", "assigned_to", "status", "priority", "is_private")
    list_filter = ("status", "priority", "is_private", "category")
    search_fields = ("title", "description")

admin.site.register(SupportComment)
admin.site.register(SupportAttachment)