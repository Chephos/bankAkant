from rest_framework.views import APIView
from rest_framework.response import Response

from . import serializers, workers, choices, exceptions


class AccountDetail(APIView):
    def get(self, request, public_id):
        try:
            account = workers.Account.get_account_by_public_id(public_id)
            account_data = serializers.AccountDetail(account).data
            return Response(data=account_data, status=200)
        except ValueError as e:
            return Response(data={"error": str(e)}, status=400)


class AccountList(APIView):
    def get(self, request):
        accounts = workers.Account.get_all_accounts()
        account_data = serializers.AccountList(accounts, many=True).data
        return Response(data=account_data, status=200)


class ManualDeposit(APIView):
    serializer_class = serializers.Deposit

    def post(self, request, public_id):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            account = workers.Account.get_account_by_public_id(public_id)
            transaction = workers.Account.deposit_to_bank_account(
                account=account,
                amount=serializer.validated_data["amount"],
                sender_details=serializer.validated_data["sender_details"],
                mode=serializer.validated_data["mode"],
                remark=serializer.validated_data.get("remark", ""),
            )
            return Response(
                data={
                    "transaction": {
                        "amount": transaction.amount,
                        "currency": transaction.currency,
                        "reference": transaction.reference,
                        "status": transaction.status,
                        "sender_details": transaction.sender_details,
                    }
                },
                status=200,
            )
        except ValueError as e:
            return Response(data={"error": str(e)}, status=400)


class Withdraw(APIView):
    serializer_class = serializers.Withdraw

    def post(self, request, public_id):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            account = workers.Account.get_account_by_public_id(public_id)
            transaction = workers.Account.withdraw_from_bank_account(
                account=account,
                amount=serializer.validated_data["amount"],
                mode=serializer.validated_data["mode"],
                category=choices.TransactionCategory.withdrawal,
            )
            return Response(
                data={
                    "transaction": {
                        "amount": transaction.amount,
                        "currency": transaction.currency,
                        "reference": transaction.reference,
                        "status": transaction.status,
                    }
                },
                status=200,
            )
        except ValueError as e:
            return Response(data={"error": str(e)}, status=400)


class Transfer(APIView):
    serializer_class = serializers.Transfer

    def post(self, request, public_id):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            sender_account = workers.Account.get_account_by_public_id(public_id)
            recipient_details = serializer.validated_data["recipient_details"]
            if workers.Account.is_sending_to_self(
                sender_account,
                recipient_details["account_number"],
                recipient_details["bank_code"],
            ):
                raise exceptions.TransferToSelf
            transaction = workers.Account.transfer_to_bank_account(
                sender_account=sender_account,
                amount=serializer.validated_data["amount"],
                recipient_details=recipient_details,
                mode=choices.TransactionMode.online,
                remark=serializer.validated_data.get("remark", ""),
            )
            return Response(
                data={
                    "transaction": {
                        "amount": transaction.amount,
                        "currency": transaction.currency,
                        "reference": transaction.reference,
                        "status": transaction.status,
                        "recipient_details": transaction.recipient_details,
                    }
                },
                status=200,
            )
        except ValueError as e:
            return Response(data={"error": str(e)}, status=400)


class WebhookEvent(APIView):
    serializer_class = serializers.WebhookEvent

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        event_mapper = {"deposit": workers.Webhook.process_deposit_event}
        event = serializer.validated_data["event"]
        data = serializer.validated_data["data"]

        if event in event_mapper:
            event_mapper[event](data)
        return Response(data={"status": "received", "event": event}, status=200)
