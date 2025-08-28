# tenant_apps/events/utils.py
import os
from datetime import datetime
from django.utils.text import slugify

def _get_tenant_from_instance(instance):
    """
    Spróbuj znaleźć tenant na różne sposoby, aby działało dla:
    - instance.tenant (MarketingMaterial, Project, Event, itp.)
    - instance.client (PromoMaterial)
    - instance.project.tenant (Task, TaskFile -> przez projekt)
    - instance.task.project.tenant (TaskFile z FK do Task)
    - instance.material.client / instance.material.tenant (MaterialUsage itp.)
    """
    # Bezpośrednio
    t = getattr(instance, "tenant", None) or getattr(instance, "client", None)
    if t:
        return t

    # Przez projekt
    project = getattr(instance, "project", None)
    if project:
        t = getattr(project, "tenant", None) or getattr(project, "client", None)
        if t:
            return t

    # Przez task -> project
    task = getattr(instance, "task", None)
    if task:
        project = getattr(task, "project", None)
        if project:
            t = getattr(project, "tenant", None) or getattr(project, "client", None)
            if t:
                return t

    # Przez material (np. MaterialUsage, PromoMaterialComment itp.)
    material = getattr(instance, "material", None)
    if material:
        t = getattr(material, "tenant", None) or getattr(material, "client", None)
        if t:
            return t

    return None


def upload_to_tenant_and_app(instance, filename: str) -> str:
    """
    Zwraca ścieżkę w stylu:
    <schema>/<app_label>/<model_name>/<YYYY>/<MM>/<slug>-<timestamp><ext>

    Działa niezależnie od tego, gdzie przechowywany jest tenant (tenant/client/projekt->tenant itd.).
    """
    tenant = _get_tenant_from_instance(instance)
    schema = getattr(tenant, "schema_name", None) or "public"

    app_label = instance._meta.app_label
    model_name = instance._meta.model_name

    # Ekstensja
    base, ext = os.path.splitext(filename)
    ext = ext or ""

    # Spróbuj wygenerować czytelny slug
    nice = None
    for attr in ("title", "name", "slug", "id"):
        val = getattr(instance, attr, None)
        if val:
            nice = str(val)
            break
    slug = slugify(nice or base)[:60] or "file"

    ts = datetime.utcnow().strftime("%Y%m%d%H%M%S")

    return f"{schema}/{app_label}/{model_name}/{datetime.utcnow():%Y/%m}/{slug}-{ts}{ext}"