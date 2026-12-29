from datetime import date, timedelta

from django import forms
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeDoneView, PasswordChangeView
from django.contrib.auth.views import PasswordResetCompleteView, PasswordResetConfirmView
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import path
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .models import Entry
from .recovery import email_settings, ready, request_reset


class Transaction(forms.ModelForm):
    amount = forms.IntegerField(label="Jumlah (Rp)", min_value=1, max_value=999_999_999_999,
                                widget=forms.NumberInput(attrs={"placeholder": "Contoh: 25000", "inputmode": "numeric"}))
    kind = forms.ChoiceField(label="Jenis", choices=Entry._meta.get_field("kind").choices, widget=forms.RadioSelect)

    class Meta:
        model = Entry
        fields = ["kind", "amount", "title", "date"]
        widgets = {
            "date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "title": forms.TextInput(attrs={"placeholder": "Contoh: Makan siang"}),
        }

    def clean_date(self):
        value = self.cleaned_data["date"]
        if not 1900 <= value.year <= 9998:
            raise forms.ValidationError("Pilih tahun antara 1900 dan 9998.")
        return value


def signup(request):
    if request.user.is_authenticated:
        return redirect("/")
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        login(request, form.save())
        return redirect("/email-pemulihan/" if ready() else "/")
    return render(request, "account.html", {"form": form, "signup": True})


def money(value):
    return ("−" if value < 0 else "") + "Rp" + f"{abs(value):,}".replace(",", ".")


@never_cache
@login_required
def dashboard(request):
    today = timezone.localdate()
    try:
        start = date.fromisoformat(request.GET.get("bulan", today.strftime("%Y-%m")) + "-01")
        if not 1900 <= start.year <= 9998 or start.day != 1:
            raise ValueError
    except ValueError:
        return HttpResponseBadRequest("Bulan tidak valid.")
    end = (start + timedelta(days=32)).replace(day=1)
    form = Transaction(request.POST if request.method == "POST" else None,
                       initial={"kind": "out", "date": today if start == today.replace(day=1) else start})
    if form.is_valid():
        entry = form.save(commit=False)
        entry.owner = request.user
        entry.save()
        return redirect("/?bulan=" + entry.date.strftime("%Y-%m"))
    entries = Entry.objects.filter(owner=request.user)
    month = entries.filter(date__gte=start, date__lt=end)

    def totals(query):
        result = query.aggregate(**{
            kind: Sum("amount", filter=Q(kind=kind), default=0) for kind in ("in", "out")
        })
        return result["in"], result["out"]

    income, expense = totals(month)
    all_in, all_out = totals(entries)
    page = Paginator(month, 15).get_page(request.GET.get("page"))
    for entry in page:
        entry.display = money(entry.amount)
    return render(request, "home.html", {
        "username": request.user.username, "form": form, "page": page,
        "month": start, "prev": start - timedelta(days=1), "next": end,
        "balance": money(all_in - all_out), "income": money(income), "expense": money(expense),
        "spent": min(100, round(expense * 100 / income)) if income else (100 if expense else 0),
        "net": money(income - expense), "net_negative": income < expense, "count": month.count(),
    })


@login_required
@require_POST
def remove(request, pk):
    entry = get_object_or_404(Entry, owner=request.user, pk=pk)
    entry.delete()
    return redirect("/?bulan=" + entry.date.strftime("%Y-%m"))


urlpatterns = [
    path("", dashboard),
    path("hapus/<int:pk>/", remove),
    path("masuk/", LoginView.as_view(template_name="account.html", redirect_authenticated_user=True)),
    path("daftar/", signup),
    path("lupa-kata-sandi/", request_reset),
    path("email-pemulihan/", email_settings),
    path("pulihkan/<uidb64>/<token>/", PasswordResetConfirmView.as_view(template_name="recovery.html"),
         name="password_reset_confirm"),
    path("pulihkan/selesai/", PasswordResetCompleteView.as_view(template_name="recovery.html",
         extra_context={"complete": True}), name="password_reset_complete"),
    path("ubah-kata-sandi/", PasswordChangeView.as_view(template_name="password.html"), name="password_change"),
    path("ubah-kata-sandi/selesai/", PasswordChangeDoneView.as_view(template_name="password.html"),
         name="password_change_done"),
    path("keluar/", LogoutView.as_view()),
]
