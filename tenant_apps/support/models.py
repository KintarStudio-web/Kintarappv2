from django.db import models
from public_apps.tenants.models import Client, User


class SupportCategory(models.Model):
    name = models.CharField("Nazwa kategorii", max_length=100)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Kategoria zgłoszenia"
        verbose_name_plural = "Kategorie zgłoszeń"


class SupportTicket(models.Model):
    STATUS_CHOICES = [
        ('new', 'Nowe'),
        ('in_progress', 'W trakcie'),
        ('resolved', 'Rozwiązane'),
        ('closed', 'Zamknięte'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Niski'),
        ('medium', 'Średni'),
        ('high', 'Wysoki'),
        ('urgent', 'Pilny'),
    ]

    tenant = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="support_tickets")
    title = models.CharField("Tytuł", max_length=255)
    description = models.TextField("Opis")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_support_tickets')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_support_tickets')
    
    category = models.ForeignKey(SupportCategory, on_delete=models.SET_NULL, null=True, blank=True)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    is_private = models.BooleanField(default=False, help_text="Widoczne tylko dla danego tenanta i administratorów")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"[{self.tenant}] {self.title}"

    class Meta:
        verbose_name = "Zgłoszenie"
        verbose_name_plural = "Zgłoszenia"


class SupportComment(models.Model):
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    content = models.TextField("Treść")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.author} ({self.created_at}): {self.content[:30]}"


class SupportAttachment(models.Model):
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to='support/attachments/')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.file.name}"