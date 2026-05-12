from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction as db_transaction
from rest_framework.decorators import action
from decimal import Decimal
from .models import *
from .serializers import *


class BaseViewSet(ModelViewSet):
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = '__all__'
    search_fields = ["id"]
    ordering_fields = "__all__"


class UserViewSet(BaseViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    search_fields = ['username', 'email']

@extend_schema_view(
    list=extend_schema(tags=["👤 Profile"]),
    retrieve=extend_schema(tags=["👤 Profile"]),
    create=extend_schema(tags=["👤 Profile"]),
)

class CustomProfileViewSet(BaseViewSet):
    queryset = CustomProfile.objects.all()
    serializer_class = CustomProfileSerializer
    search_fields = ["phone"]

@extend_schema_view(
    list=extend_schema(tags=["💰 Wallet"]),
    create=extend_schema(tags=["💰 Wallet"]),
    retrieve=extend_schema(tags=["💰 Wallet"]),
    update=extend_schema(tags=["💰 Wallet"]),
    partial_update=extend_schema(tags=["💰 Wallet"]),
    destroy=extend_schema(tags=["💰 Wallet"]),
)
class WalletViewSet(BaseViewSet):
    queryset = Wallet.objects.all()
    serializer_class = WalletSerializer
    search_fields = ['user__username']
    ordering_fields = ['balance']           


class BankCardViewSet(BaseViewSet):
    queryset = BankCard.objects.all()
    serializer_class = BankCardSerializer
    search_fields = ['card_number']


@extend_schema(tags=["📂 Categories"])
class PaymentCategoryViewSet(BaseViewSet):
    queryset = PaymentCategory.objects.all()
    serializer_class = PaymentCategorySerializer
    search_fields = ["name"]

@extend_schema_view(
    list=extend_schema(tags=["🏢 Providers"]),
    retrieve=extend_schema(tags=["🏢 Providers"]),
    create=extend_schema(tags=["🏢 Providers"]),
)

class ServiceProviderViewSet(BaseViewSet):
    queryset = ServiceProvider.objects.all()
    serializer_class = ServiceProviderSerializer
    search_fields = ["name"]

@extend_schema_view(
    list=extend_schema(tags=["🔁 Transactions"]),
    retrieve=extend_schema(tags=["🔁 Transactions"]),
)

class TransactionViewSet(BaseViewSet):
    queryset = Transaction.objects.all()
    serializer_class= TransactionSerializer
    search_fields = ["type"]
    ordering_fields = ["amount", "created_at"]

    @action(detail=False, methods=['post'])
    @extend_schema(tags=["🔁 Transactions"])
    def top_up(self, request):
        wallet_id = request.data.get("wallet_id")
        amount = Decimal(request.data.get("amount", 0))

        if amount <= 0:
            return Response({"error": "Invalid amount"}, status=400)

        try:
            wallet = Wallet.objects.get(id=wallet_id)
        except Wallet.DoesNotExist:
            return Response({"error": "Wallet not found"}, status=404)

        with db_transaction.atomic():
            wallet.balance += amount
            wallet.save()

            tx = Transaction.objects.create(
                sender_wallet=wallet,
                receiver_wallet=wallet,
                transaction_type="TOP_UP",
                amount=amount,
                commission=0,
                total_amount=amount,
                currency=wallet.currency,
                status="SUCCESS",
                description="Top up"
            )

        return Response(TransactionSerializer(tx).data, status=201)

    @action(detail=False, methods=['post'])
    @extend_schema(tags=["🔁 Transactions"])

    @action(detail=False, methods=['post'])
    def transfer(self, request):

        serializer = TransferSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        sender = data["sender"]
        receiver = data["receiver"]
        amount = data["amount"]

        if sender.balance < amount:
            return Response({"error": "Insufficient balance"}, status=400)

        with db_transaction.atomic():
            sender.balance -= amount
            receiver.balance += amount

            sender.save()
            receiver.save()

            tx = Transaction.objects.create(
                sender_wallet=sender,
                receiver_wallet=receiver,
                transaction_type="TRANSFER",
                amount=amount,
                commission=0,
                total_amount=amount,
                currency=sender.currency,
                status="SUCCESS",
                description="Transfer"
            )

        return Response(TransactionSerializer(tx).data)


    @action(detail=False, methods=['post'])
    @extend_schema(tags=["🔁 Transactions"])
    def withdraw(self, request):
        wallet_id = request.data.get("wallet_id")
        amount = Decimal(request.data.get("amount", 0))

        if amount <= 0:
            return Response({"error": "Invalid amount"}, status=400)

        try:
            wallet = Wallet.objects.get(id=wallet_id)
        except Wallet.DoesNotExist:
            return Response({"error": "Wallet not found"}, status=404)

        if wallet.balance < amount:
            return Response({"error": "Insufficient balance"}, status=400)

        with db_transaction.atomic():
            wallet.balance -= amount
            wallet.save()

            tx = Transaction.objects.create(
                sender_wallet=wallet,
                receiver_wallet=wallet,
                transaction_type="WITHDRAW",
                amount=amount,
                commission=0,
                total_amount=amount,
                currency=wallet.currency,
                status="SUCCESS",
                description="Withdraw"
            )

        return Response(TransactionSerializer(tx).data, status=201)


@extend_schema_view(
    list=extend_schema(tags=["💳 Payments"]),
    retrieve=extend_schema(tags=["💳 Payments"]),
    create=extend_schema(tags=["💳 Payments"]),
)

class PaymentViewSet(BaseViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    search_fields = ['provider__name']

    

class FavoritePaymentViewSet(BaseViewSet):
    queryset = FavoritePayment.objects.all()
    serializer_class = FavoritePaymentSerializer
    search_fields = ["title", "account_number"]


class NotificationViewSet(BaseViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    search_fields = ["title", "account_number"]



