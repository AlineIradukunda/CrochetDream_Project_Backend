from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from decimal import Decimal

from .models import Category, Product, VideoTutorial, Order, CustomRequest, PaymentTransaction
from .serializers import (
    CategorySerializer,
    ProductSerializer,
    VideoTutorialSerializer,
    OrderSerializer,
    CustomRequestSerializer,
    PaymentTransactionSerializer
)


# -------------------------------
# Category ViewSet
# -------------------------------
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


# -------------------------------
# Product ViewSet
# -------------------------------
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


# -------------------------------
# Video Tutorial ViewSet
# -------------------------------
class VideoTutorialViewSet(viewsets.ModelViewSet):
    queryset = VideoTutorial.objects.all().order_by('-created_at')
    serializer_class = VideoTutorialSerializer


# -------------------------------
# Order ViewSet
# -------------------------------
class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by('-created_at')
    serializer_class = OrderSerializer

    @action(detail=True, methods=['post'])
    def pay_deposit(self, request, pk=None):
        order = self.get_object()
        amount = Decimal(request.data.get('amount', '0'))
        method = request.data.get('method', 'momo')
        provider_ref = request.data.get('provider_reference', '')

        if amount <= 0:
            return Response({'detail': 'Invalid amount.'}, status=status.HTTP_400_BAD_REQUEST)

        expected = order.deposit_amount
        if amount < expected:
            return Response({'detail': f'Please pay at least the deposit: {expected}'}, status=status.HTTP_400_BAD_REQUEST)

        tx = PaymentTransaction.objects.create(
            order=order, amount=amount, method=method, provider_reference=provider_ref
        )
        order.amount_paid += amount
        order.status = 'deposit_paid'
        order.save()
        return Response({'detail': 'Deposit recorded', 'order_id': str(order.id), 'payment_id': str(tx.id)})

    @action(detail=True, methods=['post'])
    def confirm_delivery_payment(self, request, pk=None):
        order = self.get_object()
        amount = Decimal(request.data.get('amount', '0'))
        method = request.data.get('method', 'cod')

        if amount <= 0:
            return Response({'detail': 'Invalid amount.'}, status=status.HTTP_400_BAD_REQUEST)
        remaining = order.total_amount - order.amount_paid
        if amount < remaining:
            return Response({'detail': f'Please pay the remaining amount: {remaining}'}, status=status.HTTP_400_BAD_REQUEST)

        tx = PaymentTransaction.objects.create(order=order, amount=amount, method=method)
        order.amount_paid += amount
        order.status = 'delivered'
        order.save()
        return Response({'detail': 'Delivery payment recorded', 'order_id': str(order.id)})


# -------------------------------
# Custom Request ViewSet
# -------------------------------
class CustomRequestViewSet(viewsets.ModelViewSet):
    queryset = CustomRequest.objects.all().order_by('-created_at')
    serializer_class = CustomRequestSerializer

    @action(detail=True, methods=['post'])
    def pay_deposit(self, request, pk=None):
        cr = self.get_object()
        amount = Decimal(request.data.get('amount', '0'))
        method = request.data.get('method', 'momo')
        provider_ref = request.data.get('provider_reference', '')

        if not cr.deposit_amount or cr.deposit_amount <= 0:
            return Response({'detail': 'This request has no deposit set. Price estimate required.'}, status=status.HTTP_400_BAD_REQUEST)
        if amount < cr.deposit_amount:
            return Response({'detail': f'Please pay at least the deposit: {cr.deposit_amount}'}, status=status.HTTP_400_BAD_REQUEST)

        tx = PaymentTransaction.objects.create(
            custom_request=cr, amount=amount, method=method, provider_reference=provider_ref
        )
        cr.amount_paid += amount
        cr.status = 'deposit_paid'
        cr.save()
        return Response({'detail': 'Deposit recorded for custom request', 'request_id': str(cr.id)})


# -------------------------------
# Payment Transaction ViewSet
# -------------------------------
class PaymentTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PaymentTransaction.objects.all().order_by('-created_at')
    serializer_class = PaymentTransactionSerializer
