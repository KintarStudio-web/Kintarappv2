from django.contrib import admin
from .models import Priority, Goal, Event, EventComment, EventAttachment, MaterialUsage, EventCategory

@admin.register(EventCategory)
class EventCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "tenant", "color")
    list_filter = ("tenant",)
    search_fields = ("name", "description")

admin.site.register(Priority)
admin.site.register(Goal)

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "start_date", "end_date", "location", "is_private")
    search_fields = ("title", "description")
    list_filter = ("priority", "is_private")

admin.site.register(EventComment)
admin.site.register(EventAttachment)
admin.site.register(MaterialUsage)