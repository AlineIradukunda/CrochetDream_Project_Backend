from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet,
    ProductViewSet,
    VideoTutorialViewSet,
    OrderViewSet,
    CustomRequestViewSet,
    PaymentTransactionViewSet
)

router = DefaultRouter()
router.register('categories', CategoryViewSet, basename='category')
router.register('products', ProductViewSet, basename='product')
router.register('videos', VideoTutorialViewSet, basename='video')
router.register('orders', OrderViewSet, basename='order')
router.register('custom-requests', CustomRequestViewSet, basename='customrequest')
router.register('payments', PaymentTransactionViewSet, basename='payment')

urlpatterns = [
    path('', include(router.urls)),
]