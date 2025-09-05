from django.contrib import admin

from . import models

class IndividualCustomerAdmin(admin.ModelAdmin):
    list_display = ["first_name", "last_name", "email", "phone_number", "created"]
    readonly_fields = ["created"]
    search_fields = ["first_name", "last_name", "email", "phone_number"]


class CorporateCustomerAdmin(admin.ModelAdmin):
    list_display = [
        "company_name",
        "contact_person",
        "email",
        "phone_number",
        "created",
    ]
    readonly_fields = ["created"]
    search_fields = ["company_name", "contact_person", "email", "phone_number"]


admin.site.register(models.IndividualCustomer, IndividualCustomerAdmin)
admin.site.register(models.CorporateCustomer, CorporateCustomerAdmin)