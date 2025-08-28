# public_apps/tenants/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django_tenants.models import TenantMixin, DomainMixin

# --- Plany i limity (MVP, zgodnie z planem v2) ---
PLANS = (
    ("free", "Free"),
    ("premium", "Premium"),
    ("enterprise", "Enterprise"),
    ("ultra", "Ultra"),
)

PLAN_LIMITS = {
    "free":        {"max_projects": 1,  "max_tasks_per_project": 20,   "max_events": 5,    "max_users": 2,   "exports": [],                 "materials": False, "blog_points": False, "ai": "none"},
    "premium":     {"max_projects": 10, "max_tasks_per_project": 500,  "max_events": 100,  "max_users": 5,   "exports": ["csv"],            "materials": True,  "blog_points": False, "ai": "basic"},
    "enterprise":  {"max_projects": 50, "max_tasks_per_project": 2000, "max_events": 500,  "max_users": 25,  "exports": ["csv", "xlsx"],     "materials": True,  "blog_points": True,  "ai": "rag"},
    "ultra":       {"max_projects": 10**9, "max_tasks_per_project": 10**9, "max_events": 10**9, "max_users": 100, "exports": ["csv", "xlsx"], "materials": True, "blog_points": True, "ai": "full"},
}


class Client(TenantMixin):
    """
    Tenant (organizacja). TenantMixin wymaga pola schema_name (unikalne, <=63 znaki).
    """
    schema_name = models.CharField(max_length=63, unique=True)
    name = models.CharField(max_length=200)

    # Plan i metadane billingowe
    plan = models.CharField(max_length=20, choices=PLANS, default="free")
    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True)
    subscription_status = models.CharField(max_length=50, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    # Auto-tworzenie schematu przy save() (tworzy tabele wg TENANT_APPS)
    auto_create_schema = True

    class Meta:
        verbose_name = "Tenant (organizacja)"
        verbose_name_plural = "Tenanci (organizacje)"

    def __str__(self) -> str:
        return f"{self.name} ({self.schema_name})"

    # Helpery na limity planu
    def get_limit(self, key: str):
        return PLAN_LIMITS.get(self.plan, {}).get(key)

    @property
    def max_projects(self):
        return self.get_limit("max_projects") or 0

    @property
    def max_tasks_per_project(self):
        return self.get_limit("max_tasks_per_project") or 0

    @property
    def max_events(self):
        return self.get_limit("max_events") or 0

    @property
    def max_users(self):
        return self.get_limit("max_users") or 0

    def export_allowed(self, kind: str) -> bool:
        return kind in (self.get_limit("exports") or [])


class Domain(DomainMixin):
    """
    Domeny subdomenowe (np. firma.kintarapp.pl). DomainMixin zapewnia pola:
    - domain (unikalna nazwa domeny)
    - tenant (FK do Client)
    - is_primary (bool)
    """
    class Meta:
        verbose_name = "Domena tenanta"
        verbose_name_plural = "Domeny tenantów"

    def __str__(self) -> str:
        return self.domain


class User(AbstractUser):
    """
    Użytkownik w schemacie public (globalny), przypisany do jednego tenanta.
    Rola wprost na modelu (prosto na start); w przyszłości można rozwinąć o Membership.
    """
    tenant = models.ForeignKey(Client, related_name="users", on_delete=models.CASCADE, null=True, blank=True)
    is_owner = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)

    # Dodatkowe pola profilowe możesz dodać później (avatar, phone itp.)

    class Meta:
        verbose_name = "Użytkownik"
        verbose_name_plural = "Użytkownicy"

    def __str__(self) -> str:
        return self.username