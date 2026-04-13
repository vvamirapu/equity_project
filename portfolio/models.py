from django.db import models
from django.contrib.auth.models import User


class Investment(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="investments")
    ticker = models.CharField(max_length=10)
    quantity = models.DecimalField(max_digits=10, decimal_places=4)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    purchase_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.ticker}"

    class Meta:
        verbose_name_plural = "Investments"
        unique_together = ('user', 'ticker')
