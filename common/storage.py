# common/storage.py
import os
import datetime
from django.utils.text import slugify
from django.db import connection


def upload_to_tenant_and_app(instance, filename):
    """
    Dynamiczny path do uploadów w modelach tenantowych:
    media/<schema>/<app>/<model>/<YYYY>/<MM>/<slug>-<timestamp>.<ext>
    """

    schema = getattr(connection, "schema_name", "public")
    app_label = instance._meta.app_label
    model_name = instance.__class__.__name__.lower()

    base, ext = os.path.splitext(filename)
    safe_name = slugify(base) or "file"
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")

    return f"{schema}/{app_label}/{model_name}/{datetime.datetime.now().year}/{datetime.datetime.now().month}/{safe_name}-{timestamp}{ext}"