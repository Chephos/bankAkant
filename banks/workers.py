from . import models

class Bank:

    @staticmethod
    def get_system_bank() -> models.Bank:
        system_bank_code = "000"
        bank = models.Bank.objects.filter(code=system_bank_code).first()
        if not bank:
            raise ValueError("System bank not found")
        return bank