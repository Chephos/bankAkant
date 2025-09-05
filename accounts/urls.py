from django.urls import path

from . import views

app_name = "accounts"
urlpatterns = [
    path("<uuid:public_id>/withdraw", views.Withdraw.as_view(), name="withdraw"),
    path(
        "<uuid:public_id>/manual-deposit", views.ManualDeposit.as_view(), name="deposit"
    ),
    path("<uuid:public_id>/transfer", views.Transfer.as_view(), name="transfer"),
    path("<uuid:public_id>", views.AccountDetail.as_view(), name="detail"),
    path("", views.AccountList.as_view(), name="list"),
    path("webhook", views.WebhookEvent.as_view(), name="webhook"),
]
