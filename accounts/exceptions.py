from rest_framework.exceptions import APIException


class TransferToSelf(APIException):
    status_code = 400
    default_detail = "You cannot transfer to yourself"
    default_code = "transfer_to_self"
