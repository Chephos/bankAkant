from django.db import models

from utils.constants import BaseModel


class Customer(BaseModel):
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=11, unique=True)

    class Meta:
        abstract = True

    


class IndividualCustomer(Customer):
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class CorporateCustomer(Customer):
    company_name = models.CharField(max_length=255)
    contact_person = models.CharField(max_length=255)

    def __str__(self):
        return self.company_name
