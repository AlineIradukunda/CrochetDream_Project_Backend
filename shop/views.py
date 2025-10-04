from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.conf import settings
import requests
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

    # Fetch local products + external Unsplash images
    @action(detail=False, methods=["get"])
    def with_external_images(self, request):
        products = Product.objects.all()
        serializer = ProductSerializer(products, many=True)

        unsplash_url = "https://api.unsplash.com/search/photos"
        params = {"query": "crochet", "per_page": 30}
        headers = {"Authorization": f"Client-ID {getattr(settings, 'UNSPLASH_ACCESS_KEY', '')}"}

        try:
            response = requests.get(unsplash_url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            external_images = [
                {"id": img["id"], "image": img["urls"]["regular"], "name": img.get("alt_description") or "crochet"}
                for img in data.get("results", [])
            ]
        except Exception as e:
            external_images = []
            print("Unsplash fetch error:", e)

        return Response({
            "local_products": serializer.data,
            "external_images": external_images
        })

    # Save Unsplash images to backend safely
@action(detail=False, methods=["post"])
def save_external_images(self, request):
    unsplash_url = "https://api.unsplash.com/search/photos"
    queries = [
        "crochet",
        "crochet dress",
        "crochet clothes",
        "handmade crochet",
        "crochet bag",
        "crochet hat",
        "crochet scarf",
        "crochet blanket",
        "crochet toys",
        "crochet top",
        "crochet sweater",
        "crochet home decor",
        "crochet colorful",
        "crochet modern",
        "crochet vintage",
        "crochet people",
        "crochet portrait"
    ]
    saved_count = 0
    headers = {"Authorization": f"Client-ID {getattr(settings, 'UNSPLASH_ACCESS_KEY', '')}"}

    for q in queries:
        params = {"query": q, "per_page": 30}
        try:
            response = requests.get(unsplash_url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            for img in data.get("results", []):
                link = img["urls"]["regular"]
                # truncate name to 255 characters
                name = (img.get("alt_description") or q)[:255]
                # Avoid duplicates
                if not Product.objects.filter(image=link).exists():
                    Product.objects.create(image=link, name=name, unsplash_id=img["id"])
                    saved_count += 1
        except Exception as e:
            print(f"Unsplash fetch error for query '{q}':", e)

    return Response({"detail": f"{saved_count} images saved to backend."})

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
