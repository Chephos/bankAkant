from django.core.management.base import BaseCommand

from banks import models

class Command(BaseCommand):
    help = "Create the system bank if it doesn't exist"

    def handle(self, *args, **kwargs):
        system_bank_code = "000"
        system_bank_name = "System Bank"

        bank, created = models.Bank.objects.get_or_create(
            code=system_bank_code,
            defaults={"name": system_bank_name},
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Successfully created system bank: {bank.name} with code {bank.code}"
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    f"System bank already exists: {bank.name} with code {bank.code}"
                )
            )