from django.contrib import admin

from . import models


class AccountAdmin(admin.ModelAdmin):
    fields = ["public_id", "number", "type", "balance", "currency", "bank"]
    readonly_fields = ["public_id", "number", "type", "balance", "currency", "bank"]
    list_display = [
        "number",
        "type",
        "balance",
        "currency",
        "bank",
    ]
    list_select_related = ["bank"]
    search_fields = ["number"]


class TransactionAdmin(admin.ModelAdmin):
    fields = [
        "account",
        "amount",
        "category",
        "mode",
        "reference",
        "currency",
        "sender_details",
        "recipient_details",
    ]
    readonly_fields = [
        "account",
        "amount",
        "category",
        "mode",
        "reference",
        "currency",
        "sender_details",
        "recipient_details",
    ]
    list_display = ["account", "amount", "category", "mode", "reference", "currency"]
    list_select_related = ["account"]
    search_fields = ["account__number"]


admin.site.register(models.Account, AccountAdmin)
admin.site.register(models.Transaction, TransactionAdmin)
