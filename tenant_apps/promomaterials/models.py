from django.db import models
from django.utils import timezone
from public_apps.tenants.models import User, Client


class PromoMaterialCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='subcategories')

    class Meta:
        verbose_name = "Kategoria materiału"
        verbose_name_plural = "Kategorie materiałów"

    def __str__(self):
        return self.name


class PromoMaterial(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)  # tenant
    name = models.CharField("Nazwa", max_length=255)
    description = models.TextField("Opis", blank=True, null=True)
    category = models.ForeignKey(PromoMaterialCategory, on_delete=models.SET_NULL, null=True, blank=True)

    image = models.ImageField(upload_to='materials/', blank=True, null=True)
    quantity = models.PositiveIntegerField("Liczba sztuk", default=0)
    available_quantity = models.PositiveIntegerField("Dostępna liczba sztuk", default=0)

    is_returnable = models.BooleanField("Czy zwracalne", default=True)
    current_location = models.CharField("Aktualna lokalizacja", max_length=255, blank=True, null=True)

    status = models.CharField("Status", max_length=50, choices=[
        ('available', 'Dostępny'),
        ('in_use', 'Używany'),
        ('damaged', 'Uszkodzony'),
        ('lost', 'Zaginiony'),
    ], default='available')

    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_materials')
    notes = models.TextField("Uwagi", blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Materiał promocyjny"
        verbose_name_plural = "Materiały promocyjne"

    def __str__(self):
        return self.name


class PromoMaterialComment(models.Model):
    material = models.ForeignKey(PromoMaterial, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    content = models.TextField("Treść komentarza")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Komentarz do materiału"
        verbose_name_plural = "Komentarze do materiałów"

    def __str__(self):
        return f"Komentarz {self.user} do {self.material.name}"