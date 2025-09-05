from django.db import models

from utils.constants import BaseModel


class Bank(BaseModel):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return self.name
