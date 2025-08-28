# public_apps/tenants/management/commands/seed_tenant.py
from django.core.management.base import BaseCommand, CommandError
from django_tenants.utils import schema_context
from django.utils import timezone
from django.utils.text import slugify

from public_apps.tenants.models import Client

# BLOG (klasyczny)
from tenant_apps.blog.models import BlogCategory, BlogPost

# MARKETING (dawny „blog z punktami/materiałami”)
from tenant_apps.marketing.models import (
    MarketingCategory,
    MarketingType,
    MarketingMaterial,
    MarketingPointsLog,
)

# PROMO MATERIALS (osobny moduł, jak był)
from tenant_apps.promomaterials.models import PromoMaterialCategory, PromoMaterial

# EVENTS
from tenant_apps.events.models import EventCategory, Priority, Event

# PROJECTS
from tenant_apps.projects.models import Project, Task

# SUPPORT
from tenant_apps.support.models import SupportCategory, SupportTicket


def has_field(model, name: str) -> bool:
    return any(f.name == name for f in model._meta.get_fields())


class Command(BaseCommand):
    help = "Seed: tworzy minimalny zestaw danych demo w podanym schemacie tenanta."

    def add_arguments(self, parser):
        parser.add_argument("--schema", required=True, help="Nazwa schematu tenanta, np. 'demo'.")

    def handle(self, *args, **opts):
        schema = opts["schema"].strip()
        try:
            tenant = Client.objects.get(schema_name=schema)
        except Client.DoesNotExist:
            raise CommandError(f"Nie znaleziono tenanta o schema_name='{schema}'")

        with schema_context(schema):
            # =============== BLOG (klasyczny) ===============
            blog_cat, _ = BlogCategory.objects.get_or_create(name="News")

            # Generowanie unikalnego sluga tylko jeśli pole slug istnieje i jest unikalne
            blog_defaults = {}
            title = "Pierwszy wpis (blog klasyczny)"

            if has_field(BlogPost, "title"):
                blog_defaults["title"] = title
            if has_field(BlogPost, "category"):
                blog_defaults["category"] = blog_cat
            if has_field(BlogPost, "status"):
                blog_defaults["status"] = "draft"
            if has_field(BlogPost, "visibility"):
                blog_defaults["visibility"] = "public"
            if has_field(BlogPost, "content"):
                blog_defaults["content"] = blog_defaults.get("content", "Wpis demo")

            if has_field(BlogPost, "slug"):
                base_slug = slugify(title) or "post"
                slug = base_slug
                i = 1
                while BlogPost.objects.filter(slug=slug).exists():
                    i += 1
                    slug = f"{base_slug}-{i}"
                BlogPost.objects.get_or_create(slug=slug, defaults=blog_defaults)
            else:
                BlogPost.objects.get_or_create(**blog_defaults)

            # =============== MARKETING (gamifikacja/materiały) ===============
            # Kategorie i typ
            if has_field(MarketingCategory, "tenant"):
                mcat, _ = MarketingCategory.objects.get_or_create(
                    tenant=tenant,
                    name="Ogólne",
                    defaults={"points": 0} if has_field(MarketingCategory, "points") else {},
                )
            else:
                mcat, _ = MarketingCategory.objects.get_or_create(
                    name="Ogólne",
                    defaults={"points": 0} if has_field(MarketingCategory, "points") else {},
                )

            mtype_defaults = {"points": 10} if has_field(MarketingType, "points") else {}
            mtype, _ = MarketingType.objects.get_or_create(name="Grafika", defaults=mtype_defaults)

            # Materiał marketingowy
            mm_defaults = {}
            if has_field(MarketingMaterial, "type"):
                mm_defaults["type"] = mtype
            if has_field(MarketingMaterial, "category"):
                mm_defaults["category"] = mcat
            if has_field(MarketingMaterial, "status"):
                mm_defaults["status"] = "draft"
            if has_field(MarketingMaterial, "content"):
                mm_defaults["content"] = "Materiał demo"
            if has_field(MarketingMaterial, "date_submitted"):
                mm_defaults["date_submitted"] = timezone.now()

            # obowiązkowy tenant jeśli pole istnieje
            if has_field(MarketingMaterial, "tenant"):
                mm, _ = MarketingMaterial.objects.get_or_create(
                    tenant=tenant,
                    title="Materiał demo (marketing)" if has_field(MarketingMaterial, "title") else "Materiał demo",
                    defaults=mm_defaults,
                )
            else:
                mm, _ = MarketingMaterial.objects.get_or_create(
                    title="Materiał demo (marketing)" if has_field(MarketingMaterial, "title") else "Materiał demo",
                    defaults=mm_defaults,
                )

            # Log punktów (jeśli model istnieje i ma wymagane pola)
            if has_field(MarketingPointsLog, "tenant") and has_field(MarketingPointsLog, "material"):
                mpl_defaults = {}
                if has_field(MarketingPointsLog, "points"):
                    mpl_defaults["points"] = getattr(mtype, "points", 10)
                if has_field(MarketingPointsLog, "reason"):
                    mpl_defaults["reason"] = "Seed"
                MarketingPointsLog.objects.get_or_create(tenant=tenant, material=mm, defaults=mpl_defaults)

            # =============== PROMO MATERIALS (osobny moduł) ===============
            pmc, _ = PromoMaterialCategory.objects.get_or_create(name="Rollup")

            pm_defaults = {}
            if has_field(PromoMaterial, "quantity"):
                pm_defaults["quantity"] = 10
            if has_field(PromoMaterial, "available_quantity"):
                pm_defaults["available_quantity"] = 10
            if has_field(PromoMaterial, "description"):
                pm_defaults["description"] = "Rollup demo"

            # kategoria
            if has_field(PromoMaterial, "category"):
                pm_defaults["category"] = pmc

            # tenant (niektóre modele używają pola 'client')
            if has_field(PromoMaterial, "tenant"):
                pm_defaults["tenant"] = tenant
            elif has_field(PromoMaterial, "client"):
                pm_defaults["client"] = tenant

            PromoMaterial.objects.get_or_create(
                name="Rollup 85x200",
                defaults=pm_defaults,
            )

            # =============== EVENTS ===============
            ec_defaults = {}
            if has_field(EventCategory, "tenant"):
                ec_defaults["tenant"] = tenant
            event_cat, _ = EventCategory.objects.get_or_create(name="Wystawa", defaults=ec_defaults)

            prio, _ = Priority.objects.get_or_create(
                name="Normal",
                defaults={"color": "#00aa00"} if has_field(Priority, "color") else {},
            )

            ev_defaults = {
                "start_date": timezone.now().date(),
            }
            if has_field(Event, "category"):
                ev_defaults["category"] = event_cat
            if has_field(Event, "priority"):
                ev_defaults["priority"] = prio
            if has_field(Event, "description"):
                ev_defaults["description"] = "Demo event"

            if has_field(Event, "tenant"):
                Event.objects.get_or_create(tenant=tenant, title="Demo event", defaults=ev_defaults)
            else:
                Event.objects.get_or_create(title="Demo event", defaults=ev_defaults)

            # =============== PROJECTS ===============
            prj_defaults = {}
            if has_field(Project, "status"):
                prj_defaults["status"] = "new"
            if has_field(Project, "description"):
                prj_defaults["description"] = "Projekt demo"

            if has_field(Project, "tenant"):
                prj, _ = Project.objects.get_or_create(tenant=tenant, title="Projekt Demo", defaults=prj_defaults)
            else:
                prj, _ = Project.objects.get_or_create(title="Projekt Demo", defaults=prj_defaults)

            task_defaults = {}
            if has_field(Task, "status"):
                task_defaults["status"] = "todo"
            Task.objects.get_or_create(project=prj, title="Pierwsze zadanie", defaults=task_defaults)

            # =============== SUPPORT ===============
            sc, _ = SupportCategory.objects.get_or_create(name="Ogólne")

            ticket_defaults = {}
            if has_field(SupportTicket, "description"):
                ticket_defaults["description"] = "Pierwszy ticket"
            if has_field(SupportTicket, "status"):
                ticket_defaults["status"] = "open"
            if has_field(SupportTicket, "priority"):
                ticket_defaults["priority"] = "normal"

            if has_field(SupportTicket, "tenant"):
                SupportTicket.objects.get_or_create(
                    tenant=tenant, title="Ticket testowy", category=sc, defaults=ticket_defaults
                )
            else:
                SupportTicket.objects.get_or_create(title="Ticket testowy", category=sc, defaults=ticket_defaults)

        self.stdout.write(self.style.SUCCESS(f"OK ✅ Seed wykonany dla schematu '{schema}'"))