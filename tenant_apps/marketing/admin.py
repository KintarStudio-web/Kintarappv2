from django.contrib import admin
from .models import MarketingCategory, MarketingType, MarketingMaterial, MarketingPointsLog, MarketingComment

admin.site.register(MarketingCategory)
admin.site.register(MarketingType)

@admin.register(MarketingMaterial)
class MarketingMaterialAdmin(admin.ModelAdmin):
    list_display = ("title", "tenant", "status", "date_submitted")
    list_filter = ("status", "type")
    search_fields = ("title", "content")

admin.site.register(MarketingPointsLog)
admin.site.register(MarketingComment)