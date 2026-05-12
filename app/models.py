from django.db import models
from django.contrib.auth.models import User

class CustomProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=20)
    birth_date = models.DateField(null=True, blank=True)
    address = models.CharField(max_length=200, blank=True)
    passport_number = models.CharField(max_length=30)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username


class Wallet(models.Model):
    CURRENCY_CHOICES = [
        ("TJS", 'Somoni'),
        ("USD", 'Dollar'),
        ("RUB", "Rubble"),
    ]

    STATUS_CHOICES = [
        ("ACTIVE", 'Active'),
        ("BLOCKED", 'Blocked'),
        ("CLOSED", 'Closed'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)  
    wallet_number = models.CharField(max_length=20, unique=True)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0) 
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default="TJS")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ACTIVE')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.wallet_number


class BankCard(models.Model):
    CARD_TYPE_CHOICES = [
        ('VISA', 'visa'),
        ('MASTERCARD', 'Mastercard'),
        ('KORTI_MILLI', 'National'),
        ('OTHER', 'Other')

    ]   

    STATUS_CHOICES = [
        ("ACTIVE", 'Active'),
        ("BLOCKED", 'Blocked'),
        ("CLOSED", 'Closed'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)  
    card_holder = models.CharField(max_length=100)
    masked_pan = models.CharField(max_length=30)
    card_type = models.CharField(max_length=20, choices=CARD_TYPE_CHOICES)
    expire_month = models.IntegerField()
    expire_year = models.IntegerField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.masked_pan


class Transaction(models.Model):
    TYPE_CHOICES = [
        ('TOP_UP', 'Top Up'),
        ('TRANSFER', 'Transfer'),
        ('PAYMENT', 'Payment'),
        ('WITHDRAW', 'Withdraw'),
    ]

        
    STATUS_CHOICES = [
        ("ACTIVE", 'Active'),
        ("BLOCKED", 'Blocked'),
        ("CLOSED", 'Closed'),
    ]

    sender_wallet = models.ForeignKey(
        Wallet,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sent_transactions"
    )

    receiver_wallet = models.ForeignKey(
        Wallet,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="received_transactions"
    )

    transaction_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    comission = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3,  default='TJS')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    description = models.CharField(max_length=255, blank=True)
    created_at= models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_type} - {self.amount}"


class PaymentCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class ServiceProvider(models.Model):

    category = models.ForeignKey(PaymentCategory, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    account_mask = models.CharField(max_length=50)
    min_amount = models.DecimalField(max_digits=10, decimal_places=2)
    max_amount = models.DecimalField(max_digits=10, decimal_places=2)
    commission_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Payment(models.Model):

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("SUCCESS", "Success"),
        ("FAILED", "Failed"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE)
    provider = models.ForeignKey(ServiceProvider, on_delete=models.CASCADE)
    account_number = models.CharField(max_length=50)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    commission = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="PENDING")

    transaction = models.OneToOneField(
        Transaction,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)


class FavoritePayment(models.Model):

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    provider = models.ForeignKey(ServiceProvider, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    account_number = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)


class Notification(models.Model):

    TYPE_CHOICES = [
        ("TRANSACTION", "Transaction"),
        ("PAYMENT", "Payment"),
        ("SYSTEM", "System"),
        ("CARD", "Card"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)   




