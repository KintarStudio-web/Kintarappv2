from django.db import models
from django.conf import settings
from django.utils import timezone
from django.contrib.auth import get_user_model
from public_apps.tenants.models import Client 
from tenant_apps.promomaterials.models import PromoMaterial
from common.storage import upload_to_tenant_and_app

User = get_user_model()

class EventCategory(models.Model):
    tenant = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="event_categories")
    name = models.CharField(max_length=120)
    color = models.CharField(max_length=20, default="#0070b9", help_text="HEX, np. #0070b9")
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Kategoria wydarzeń"
        verbose_name_plural = "Kategorie wydarzeń"
        ordering = ["name"]

    def __str__(self):
        return self.name

class Priority(models.Model):
    name = models.CharField(max_length=50)
    color = models.CharField(max_length=20, default="#0070b9")  # HEX kolor

    def __str__(self):
        return self.name


class Goal(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class Event(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True, null=True)

    start_date = models.DateField()
    start_time = models.TimeField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    end_time = models.TimeField(blank=True, null=True)

    priority = models.ForeignKey(Priority, on_delete=models.SET_NULL, null=True, blank=True)
    goals = models.ManyToManyField(Goal, blank=True, related_name="events")

    is_private = models.BooleanField(default=False)

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="created_events")
    participants = models.ManyToManyField(User, related_name="events_participating", blank=True)

    promomaterials = models.ManyToManyField(PromoMaterial, blank=True, related_name="linked_events")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Future logic for recurring events, reminders etc.
    send_reminder = models.BooleanField(default=True)
    reminder_days_before = models.PositiveIntegerField(default=3)

    def __str__(self):
        return self.title


class EventComment(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Komentarz {self.author} do wydarzenia {self.event}"


class EventAttachment(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to="events/attachments/")
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Załącznik do {self.event.title}"
    
class MaterialUsage(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="material_usages")
    material = models.ForeignKey(PromoMaterial, on_delete=models.CASCADE, related_name="usages")

    quantity_used = models.PositiveIntegerField(default=0)
    is_returnable = models.BooleanField(default=True)
    returned = models.BooleanField(default=False)

    used_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="material_usages")
    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    returned_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.quantity_used} × {self.material.name} @ {self.event.title}"

    def mark_as_returned(self):
        if self.is_returnable:
            self.returned = True
            self.returned_at = timezone.now()
            self.save()
            # Można też zwiększyć ilość dostępnych materiałów w PromoMaterial
            self.material.quantity += self.quantity_used
            self.material.save()