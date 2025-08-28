from allauth.account.forms import SignupForm
from django import forms
from public_apps.tenants.models import Client
import re

class CustomSignupForm(SignupForm):
    organization_name = forms.CharField(
        label="Nazwa organizacji",
        max_length=100,
        help_text="Na podstawie tej nazwy zostanie utworzona subdomena (np. twojafirma.kintarapp.pl)"
    )

    def clean_organization_name(self):
        name = self.cleaned_data['organization_name']
        slug = re.sub(r'\W+', '', name).lower()

        if Client.objects.filter(schema_name=slug).exists():
            raise forms.ValidationError("Organizacja o takiej nazwie (subdomena) już istnieje. Wybierz inną nazwę.")

        return name