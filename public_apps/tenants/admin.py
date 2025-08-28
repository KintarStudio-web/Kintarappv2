# public_apps/tenants/admin.py
from django.contrib import admin
from .models import Client, Domain, User

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("name", "schema_name", "plan", "created_at")
    search_fields = ("name", "schema_name")
    list_filter = ("plan",)

@admin.register(Domain)
class DomainAdmin(admin.ModelAdmin):
    list_display = ("domain", "tenant", "is_primary")
    search_fields = ("domain",)
    list_filter = ("is_primary",)

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "tenant", "is_owner", "is_admin", "is_active", "is_staff")
    list_filter = ("tenant", "is_owner", "is_admin", "is_active", "is_staff")
    search_fields = ("username", "email")