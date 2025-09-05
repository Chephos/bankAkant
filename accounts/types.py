from dataclasses import dataclass


@dataclass
class WebhookDeposit:
    amount: int
    mode: str
    sender_details: dict
    recipient_details: dict
    reference: str
    remark: str = None


