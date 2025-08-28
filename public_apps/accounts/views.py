from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django_tenants.utils import get_tenant_model, get_tenant_domain_model, get_tenant
from public_apps.tenants.models import Client, Domain, User
from django.contrib.sites.models import Site
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from public_apps.accounts.forms import CustomSignupForm
from django_tenants.utils import schema_context
import re
from django.conf import settings
from allauth.account.views import SignupView
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()

def slugify(text):
    return re.sub(r'\W+', '', text).lower()


@login_required
def email_confirmed_view(request):
    return render(request, "account/email_confirmed.html")

class CustomSignupView(SignupView):
    form_class = CustomSignupForm

    def form_valid(self, form):
        response = super().form_valid(form)
        user = self.user

        # Używamy tylko organization_name
        org_name = form.cleaned_data['organization_name']
        org_slug = slugify(org_name)

        schema_name = org_slug
        domain_url = f"{org_slug}.{settings.DEFAULT_DOMAIN}"

        # Tworzymy tenanta i domenę w PUBLIC
        with schema_context('public'):
            tenant = Client.objects.create(
                schema_name=schema_name,
                name=f"Organizacja {org_name}",
                plan="free"
            )
            Domain.objects.create(
                domain=domain_url,
                tenant=tenant,
                is_primary=True
            )

        # Przypisujemy użytkownika do nowego tenanta jako owner
        from public_apps.tenants.models import User as TenantUser
        with schema_context(schema_name):
            TenantUser.objects.filter(id=user.id).update(is_owner=True, tenant=tenant)

        return redirect(f"http://{domain_url}:8000/dashboard/")

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)

            # Wygeneruj nazwę schematu z username
            org_slug = slugify(user.username)

            # Stwórz tenanta (Client)
            client = Client.objects.create(
                schema_name=org_slug,
                name=user.username,
                plan="free"
            )

            # Stwórz domenę subdomenową
            domain = Domain.objects.create(
                domain=f"{org_slug}.lvh.me",  # na produkcji zmień na f"{org_slug}.kintarapp.pl"
                tenant=client,
                is_primary=True
            )

            # Przypisz użytkownika do tego tenanta i zapisz
            user.tenant = client
            user.is_owner = True
            user.save()

            # Zaloguj i przekieruj na dashboard
            login(request, user)
            return redirect(f"http://{domain.domain}:8000/")  # uwaga: na produkcji usuń ":8000"
    else:
        form = UserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})

@login_required
def redirect_after_login(request):
    user = request.user

    # Przykład: użytkownik ma pole client jako FK do Client (tenanta)
    client = getattr(user, "client", None)

    if client:
        domain_obj = Domain.objects.filter(tenant=client).first()
        if domain_obj:
            return redirect(f"https://{domain_obj.domain}/app/")

    # Jeśli coś nie działa, przekieruj na główną stronę
    return redirect("/")



@login_required
def after_login(request):
    # Znajdź tenant powiązany z użytkownikiem
    tenant_model = get_tenant_model()
    domain_model = get_tenant_domain_model()

    user_email = request.user.email

    try:
        tenant = tenant_model.objects.get(owner=request.user)
    except tenant_model.DoesNotExist:
        return redirect('/no-tenant/')  # Tymczasowo, na wypadek błędów

    domain = domain_model.objects.get(tenant=tenant)

    # Przekieruj do domeny tenanta (np. firma1.kintarapp.pl)
    return redirect(f"https://{domain.domain}/app/")


def tenant_dashboard(request):
    tenant = get_tenant(request)
    return render(request, 'accounts/dashboard.html', {'tenant': tenant})
