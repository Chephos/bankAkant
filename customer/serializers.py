from rest_framework import serializers

from . import models


class IndividualCustomer(serializers.Serializer):
    public_id = serializers.UUIDField()
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    phone_number = serializers.CharField(max_length=11)


class CorporateCustomer(serializers.Serializer):
    public_id = serializers.UUIDField()
    company_name = serializers.CharField(max_length=255)
    contact_person = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    phone_number = serializers.CharField(max_length=11)


class GenericCustomerField(serializers.RelatedField):
    def to_representation(self, value):
        if isinstance(value, models.IndividualCustomer):
            serializer = IndividualCustomer(value)
        elif isinstance(value, models.CorporateCustomer):
            serializer = CorporateCustomer(value)
        else:
            raise Exception("Unexpected type of customer")

        return serializer.data
