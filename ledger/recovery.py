import json
import logging
import secrets
import time
from http.client import HTTPException
from urllib.request import Request, urlopen

from django import forms
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.core.cache import cache
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.views.decorators.cache import never_cache


class AddressForm(forms.Form):
    email = forms.EmailField(label="Email pemulihan", max_length=254)
    password = forms.CharField(label="Kata sandi Saku saat ini", strip=False, widget=forms.PasswordInput)


class CodeForm(forms.Form):
    code = forms.RegexField(r"^[0-9]{6}$", label="Kode 6 digit", max_length=6,
                           widget=forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "one-time-code"}))


class ResetForm(forms.Form):
    username = forms.CharField(label="Nama pengguna", max_length=150)
    email = forms.EmailField(label="Email terverifikasi", max_length=254)


def deliver(address, subject, text):
    payload = {"sender": {"name": "Saku", "email": settings.BREVO_SENDER},
               "to": [{"email": address}], "subject": subject, "textContent": text}
    req = Request("https://api.brevo.com/v3/smtp/email", data=json.dumps(payload).encode(),
                  headers={"Content-Type": "application/json", "api-key": settings.BREVO_API_KEY})
    try:
        with urlopen(req, timeout=8) as response:
            return response.status == 201 and bool(json.load(response).get("messageId"))
    except (OSError, HTTPException, ValueError) as exc:
        logging.getLogger(__name__).error("Pengiriman Brevo gagal: %s (%s)", type(exc).__name__,
                                          getattr(exc, "code", "-"))
        return False


def ready():
    return bool(settings.BREVO_API_KEY and settings.BREVO_SENDER)


@never_cache
@login_required
def email_settings(request):
    user = request.user
    if request.method == "POST" and "cancel" in request.POST:
        request.session.pop("verify_email", None)
        return redirect("/email-pemulihan/")
    pending = request.session.get("verify_email")
    data = request.POST if request.method == "POST" else None
    form = CodeForm(data) if pending else AddressForm(data)
    if ready() and form.is_valid():
        if pending:
            if time.time() >= pending["expires"] or pending["tries"] <= 0:
                request.session.pop("verify_email")
                form.add_error(None, "Kode tidak berlaku lagi. Minta kode baru.")
            elif secrets.compare_digest(pending["code"], form.cleaned_data["code"]):
                user.email = pending["email"]
                user.save(update_fields=["email"])
                request.session.pop("verify_email")
                return redirect("/email-pemulihan/")
            else:
                pending["tries"] -= 1
                request.session["verify_email"] = pending
                form.add_error("code", "Kode tidak cocok. Periksa emailmu.")
        elif not user.check_password(form.cleaned_data["password"]):
            form.add_error("password", "Kata sandi salah.")
        elif not cache.add(f"verify:{user.pk}", True, timeout=60):
            form.add_error(None, "Tunggu satu menit sebelum meminta kode lagi.")
        else:
            address = form.cleaned_data["email"]
            code = f"{secrets.randbelow(1000000):06d}"
            if deliver(address, "Verifikasi email Saku",
                       f"Kode Saku: {code}. Berlaku 10 menit. Jangan bagikan kode ini kepada siapa pun."):
                request.session["verify_email"] = {"email": address, "code": code,
                                                   "expires": time.time() + 600, "tries": 5}
                return redirect("/email-pemulihan/")
            form.add_error(None, "Kode gagal dikirim. Coba lagi nanti.")
    return render(request, "recovery.html", {"setup": True, "pending": bool(pending),
                  "address": user.email, "form": form, "ready": ready()})


@never_cache
def request_reset(request):
    form = ResetForm(request.POST if request.method == "POST" else None)
    if ready() and form.is_valid():
        user = User.objects.filter(username=form.cleaned_data["username"], is_active=True).first()
        if (user and user.email and user.email == form.cleaned_data["email"]
                and user.has_usable_password() and cache.add(f"reset:{user.pk}", True, timeout=60)):
            link = request.build_absolute_uri(reset_path(user))
            if not deliver(user.email, "Atur ulang kata sandi Saku",
                           f"Buka tautan ini dalam 15 menit:\n{link}\nAbaikan jika kamu tidak memintanya."):
                logging.getLogger(__name__).error("Email pemulihan tidak terkirim")
        return render(request, "recovery.html", {"requested": True})
    return render(request, "recovery.html", {"help_only": True, "form": form, "ready": ready()})


def reset_path(user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    return reverse("password_reset_confirm", args=[uid, default_token_generator.make_token(user)])


def issue_link():
    username = input("Nama pengguna Saku: ").strip()
    user = User.objects.filter(username=username, is_active=True).first()
    if not user or not user.has_usable_password():
        raise SystemExit("Akun tidak ditemukan atau tidak aktif.")
    if input(f"Sudah verifikasi pemilik {user.username} lewat jalur tepercaya? Ketik YA: ") != "YA":
        raise SystemExit("Dibatalkan.")
    print("https://sakuku2026.pythonanywhere.com" + reset_path(user))
