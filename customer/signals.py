from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType

from . import models
from accounts import workers as account_workers


@receiver(post_save, sender=models.IndividualCustomer)
@receiver(post_save, sender=models.CorporateCustomer)
def create_bank_account(sender, instance, created, **kwargs):
    if created:
        account_workers.Account.create_account_for_customer(instance)
