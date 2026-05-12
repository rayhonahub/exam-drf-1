from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import *

router = DefaultRouter()

router.register(r'profiles', CustomProfileViewSet)
router.register(r'wallets', WalletViewSet)
router.register(r'cards', BankCardViewSet)
router.register(r'transactions', TransactionViewSet)
router.register(r'payment-categories', PaymentCategoryViewSet)
router.register(r'providers', ServiceProviderViewSet)
router.register(r'payments', PaymentViewSet)
router.register(r'favorites', FavoritePaymentViewSet)
router.register(r'notifications', NotificationViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
]