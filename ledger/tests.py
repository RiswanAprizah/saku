from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import Client, TestCase, override_settings

from .models import Entry
from .recovery import reset_path


class LedgerTests(TestCase):
    def test_shared_account_and_monthly_totals(self):
        password = "Example-only-1845"
        self.client.post("/daftar/", {"username": "contoh", "password1": password, "password2": password})
        for kind, amount, day in [("in", 50000, "2026-12-31"), ("out", 7500, "2027-01-01")]:
            response = self.client.post("/", {"kind": kind, "amount": amount, "title": "Tes", "date": day})
            self.assertRedirects(response, "/?bulan=" + day[:7])
        phone = Client()
        phone.post("/masuk/", {"username": "contoh", "password": password})
        response = phone.get("/?bulan=2027-01")
        self.assertContains(response, "Rp42.500")
        self.assertContains(response, "Rp7.500")
        self.assertNotContains(response, "Rp50.000")

    def test_other_account_and_invalid_amount(self):
        owner = User.objects.create_user("pertama")
        entry = Entry.objects.create(owner=owner, title="Rahasia", date="2026-11-23", kind="in", amount=500)
        self.client.force_login(User.objects.create_user("kedua"))
        self.assertNotContains(self.client.get("/?bulan=2026-11"), "Rahasia")
        self.assertEqual(self.client.post(f"/hapus/{entry.pk}/").status_code, 404)
        self.client.post("/", {"kind": "in", "amount": -1, "title": "Tes", "date": "2026-11-23"})
        self.assertEqual(Entry.objects.count(), 1)
        self.client.force_login(owner)
        self.client.post(f"/hapus/{entry.pk}/")
        self.assertFalse(Entry.objects.exists())


class PasswordTests(TestCase):
    def setUp(self):
        self.old = "Example-only-1845"
        self.new = "Example-only-2746"
        self.user = User.objects.create_user("contoh", password=self.old)
        self.fields = {"old_password": self.old, "new_password1": self.new, "new_password2": self.new}

    def test_change_keeps_current_device_and_transactions(self):
        self.assertRedirects(self.client.get("/ubah-kata-sandi/"), "/masuk/?next=/ubah-kata-sandi/")
        self.client.force_login(self.user)
        phone = Client()
        phone.force_login(self.user)
        Entry.objects.create(owner=self.user, title="Gaji", date="2026-12-01", kind="in", amount=500)
        self.assertContains(self.client.get("/"), 'href="/ubah-kata-sandi/"')
        result = self.client.post("/ubah-kata-sandi/", self.fields, follow=True)
        self.assertContains(result, "Kata sandi berhasil diubah")
        self.assertContains(self.client.get("/?bulan=2026-12"), "Gaji")
        self.assertRedirects(phone.get("/"), "/masuk/?next=/")
        self.assertTrue(phone.login(username=self.user.username, password=self.new))

    def test_reject_invalid_changes(self):
        self.client.force_login(self.user)
        for changes in [{"old_password": "salah"}, {"new_password2": "beda"},
                        {"new_password1": "Ab3!", "new_password2": "Ab3!"}]:
            response = self.client.post("/ubah-kata-sandi/", self.fields | changes)
            self.assertTrue(response.context["form"].errors)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(self.old))

    @override_settings(BREVO_SENDER="test@example.org", BREVO_API_KEY="test")
    def test_recovery_without_email(self):
        self.assertContains(self.client.get("/masuk/"), "Lupa kata sandi?")
        self.assertContains(self.client.get("/lupa-kata-sandi/"), "15 menit")
        link = reset_path(self.user)
        form = self.client.get(link, follow=True)
        self.assertContains(form, "Buat kata sandi baru")
        result = self.client.post(form.redirect_chain[-1][0], {
            "new_password1": self.new, "new_password2": self.new,
        }, follow=True)
        self.assertContains(result, "Kata sandi berhasil diatur ulang")
        self.assertContains(self.client.get(link, follow=True), "Tautan tidak berlaku")
        self.assertTrue(self.client.login(username=self.user.username, password=self.new))

    def test_expired_link(self):
        from datetime import datetime, timedelta
        from django.contrib.auth.tokens import default_token_generator
        with patch.object(default_token_generator, "_now", return_value=datetime.now() - timedelta(minutes=16)):
            link = reset_path(self.user)
        self.assertContains(self.client.get(link, follow=True), "Tautan tidak berlaku")

    @override_settings(BREVO_SENDER="test@example.org", BREVO_API_KEY="test")
    @patch("ledger.recovery.deliver", return_value=True)
    def test_email_must_be_verified_before_reset(self, send):
        cache.clear()
        self.addCleanup(cache.clear)
        address = "contoh@example.org"
        details = {"username": self.user.username, "email": address}
        self.client.force_login(self.user)
        self.client.post("/email-pemulihan/", {"email": address, "password": self.old})
        code = send.call_args.args[2].split(": ")[1][:6]
        wrong = "111111" if code != "111111" else "000000"
        self.client.post("/email-pemulihan/", {"code": wrong})
        visitor = Client()
        before = visitor.post("/lupa-kata-sandi/", details)
        self.assertEqual(send.call_count, 1)
        result = self.client.post("/email-pemulihan/", {"code": code}, follow=True)
        self.assertContains(result, "Email terverifikasi")
        after = visitor.post("/lupa-kata-sandi/", details)
        self.assertEqual(before.content, after.content)
        self.assertEqual(send.call_count, 2)
        self.assertEqual(send.call_args.args[0], address)
        link = send.call_args.args[2].splitlines()[1]
        self.assertContains(visitor.get(link, follow=True), "Buat kata sandi baru")
        visitor.post("/lupa-kata-sandi/", details)
        self.assertEqual(send.call_count, 2)
