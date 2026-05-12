from django.contrib.auth.models import User
from rest_framework import serializers
from django.db import transaction as db_transaction
from .models import *

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name", "email"]


class CustomProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomProfile
        fields = "__all__"


class WalletSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Wallet      
        fields = "__all__"
        read_only_fields = ["balance"]


class BankCardSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = BankCard
        fields = '__all__'

    def validate_expire_month(self, value):
        if value < 1 or value > 12:
            raise serializers.ValidationError("expire_month must be 1-12")
        return value

    def validate(self, attrs):
        import datetime
        year = attrs.get("expire_year")
        month = attrs.get("expire_month")

        now = datetime.datetime.now()
        if year < now.year or(year == now.year and month < now.month):
            raise serializers.ValidationError("Card is already expired")
        return attrs


class PaymentCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentCategory
        fields = '__all__'

class ServiceProviderSerializer(serializers.ModelSerializer):
    category = PaymentCategorySerializer(read_only=True)

    class Meta:
        model = ServiceProvider
        fields = '__all__'


class TransactionSerializer(serializers.ModelSerializer):
    sender_wallet = WalletSerializer(read_only=True)
    receiver_wallet = WalletSerializer(read_only=True)
    class Meta:
        model = Transaction
        fields = '__all__'
        read_only_fields = ["status", "created_at"]


class TopUpSerializers(serializers.Serializer):
    wallet_id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)

    def validate(self, attrs):
        try:
            wallet = Wallet.objects.get(id=attrs['wallet_id'])
        except Wallet.DoesNotExist:
            raise serializers.ValidationError("Wallet not found")
        if attrs['amount'] <=0:
            raise serializers.ValidationError('Invalid amount')
        attrs['wallet'] = wallet
        return attrs



class TransferSerializer(serializers.Serializer):
    sender_id = serializers.IntegerField()
    receiver_id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)


    def validate(self, attrs):
        if attrs["sender_id"] == attrs["receiver_id"]:
            raise serializers.ValidationError('Cannot send to same wallet')
        try:
            sender = Wallet.objects.get(id=attrs['sender_id'])
            receiver = Wallet.objects.get(id=attrs["receiver_id"])  
        except Wallet.DoesNotExist:
            raise serializers.ValidationError('Wallet not found')

        if sender.balance < attrs['amount']:
            raise serializers.ValidationError('Insuffucient balance')
        attrs["sender"] = sender
        attrs['receiver'] = receiver
        return attrs

class PaymentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    provider = ServiceProviderSerializer(read_only=True)
    wallet = WalletSerializer(read_only=True)

    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ["status", "commission", "total_amount", "transaction"]

class FavoritePaymentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    provider = ServiceProviderSerializer(read_only = True)

    class Meta:
        model = FavoritePayment
        fields = '__all__'


class NotificationSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model= Notification
        fields  = '__all__'


