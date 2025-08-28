from django.contrib import admin
from .models import PromoMaterialCategory, PromoMaterial, PromoMaterialComment

@admin.register(PromoMaterialCategory)
class PromoMaterialCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent")
    search_fields = ("name",)

@admin.register(PromoMaterial)
class PromoMaterialAdmin(admin.ModelAdmin):
    list_display = ("name", "client", "category", "status", "available_quantity", "quantity")
    list_filter = ("status", "category")
    search_fields = ("name", "description")

admin.site.register(PromoMaterialComment)