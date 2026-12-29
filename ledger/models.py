from django.db import models


class Entry(models.Model):
    owner = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    kind = models.CharField("Jenis", max_length=3, choices=[("out", "Pengeluaran"), ("in", "Pemasukan")])
    amount = models.PositiveBigIntegerField("Jumlah (Rp)")
    title = models.CharField("Keterangan", max_length=80)
    date = models.DateField("Tanggal")

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [models.Index(fields=["owner", "date"])]
