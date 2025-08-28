from django.db import models
from django.utils import timezone
from public_apps.tenants.models import Client, User
from django.urls import reverse
from tinymce.models import HTMLField
from common.storage import upload_to_tenant_and_app


class MarketingCategory(models.Model):
    tenant = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=250)
    points = models.IntegerField(default=0)

    class Meta:
        verbose_name = "Kategoria marketingowa"
        verbose_name_plural = "Kategorie marketingowe"

    def __str__(self):
        return self.name


class MarketingType(models.Model):
    name = models.CharField(max_length=100)
    points = models.IntegerField(default=0)

    class Meta:
        verbose_name = "Typ materiału"
        verbose_name_plural = "Typy materiałów"

    def __str__(self):
        return self.name


class MarketingMaterial(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Wersja robocza'),
        ('pending', 'Oczekuje na akceptację'),
        ('to_be_revised', 'Do poprawy'),
        ('rejected', 'Odrzucony'),
        ('published', 'Opublikowany'),
        ('archived', 'Zarchiwizowany'),
    ]

    STATUS_CLASSES = {
        'draft': 'bg-soft-warning text-warning',
        'pending': 'bg-soft-danger text-danger',
        'to_be_revised': 'bg-soft-info text-info',
        'rejected': 'bg-soft-danger text-danger',
        'published': 'bg-soft-success text-success',
        'archived': 'bg-soft-secondary text-secondary',
    }

    tenant = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True)
    title = models.CharField(max_length=250)
    type = models.ForeignKey(MarketingType, on_delete=models.SET_NULL, null=True)
    categories = models.ManyToManyField(MarketingCategory, blank=True)
    content_mini = HTMLField(null=True, blank=True)
    content = HTMLField(blank=True, null=True)
    date_submitted = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')

    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='submitted_marketing')
    collaborators = models.ManyToManyField(User, blank=True, related_name='collaborated_marketing')
    server_link = models.URLField(max_length=500, null=True, blank=True)
    future_date = models.CharField(max_length=250, blank=True, null=True)
    image = models.ImageField(upload_to=upload_to_tenant_and_app, null=True, blank=True)
    attachment = models.FileField(upload_to=upload_to_tenant_and_app, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Materiał marketingowy"
        verbose_name_plural = "Materiały marketingowe"

    def __str__(self):
        return f'{self.title} ({self.author})'

    def get_status_class(self):
        return self.STATUS_CLASSES.get(self.status, 'bg-soft-secondary text-secondary')

    def get_absolute_url(self):
        return reverse('marketing-detail', kwargs={'pk': self.pk})


class MarketingPointsLog(models.Model):
    tenant = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    material = models.ForeignKey(MarketingMaterial, on_delete=models.SET_NULL, null=True)
    points_awarded = models.IntegerField()
    date_awarded = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Log punktów"
        verbose_name_plural = "Logi punktów"

    def __str__(self):
        return f'{self.user} +{self.points_awarded} pkt'


class MarketingComment(models.Model):
    tenant = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True)
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='marketing_comments')
    material = models.ForeignKey(MarketingMaterial, on_delete=models.CASCADE, related_name='comments')
    body = HTMLField(blank=True, null=True)
    is_system_comment = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Komentarz marketingowy"
        verbose_name_plural = "Komentarze marketingowe"

    def __str__(self):
        return f'{self.author} - {self.body[:30]}...'