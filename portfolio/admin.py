from django.contrib import admin
from .models import Investment


@admin.register(Investment)
class InvestmentAdmin(admin.ModelAdmin):
    list_display = ('ticker', 'user', 'quantity', 'purchase_price')
    search_fields = ('ticker',)
