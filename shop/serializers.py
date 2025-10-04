from rest_framework import serializers
from .models import Category, Product, VideoTutorial, Order, OrderItem, CustomRequest, PaymentTransaction

# -------------------------------
# Category Serializer
# -------------------------------
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']

# -------------------------------
# Product Serializer
# -------------------------------
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'image', 'unsplash_id']
        extra_kwargs = {
            'name': {'required': True},
            'image': {'required': False, 'allow_null': True},
            'unsplash_id': {'required': False, 'allow_null': True},
        }

# -------------------------------
# Video Tutorial Serializer
# -------------------------------
class VideoTutorialSerializer(serializers.ModelSerializer):
    class Meta:
        model = VideoTutorial
        fields = ['id', 'title', 'description', 'video_url', 'created_at']

# -------------------------------
# Order Item Serializer
# -------------------------------
class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        write_only=True, queryset=Product.objects.all(), source='product'
    )

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_id', 'quantity', 'unit_price']

# -------------------------------
# Order Serializer
# -------------------------------
class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = [
            'id', 'customer_name', 'customer_email', 'customer_phone', 
            'delivery_address', 'items', 'total_amount', 'deposit_amount', 
            'amount_paid', 'status', 'free_delivery', 'estimated_delivery_date', 
            'created_at'
        ]
        read_only_fields = ['total_amount', 'deposit_amount', 'amount_paid', 'status', 'created_at']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        order = Order.objects.create(**validated_data)
        for item in items_data:
            product = item['product']
            quantity = item.get('quantity', 1)
            unit_price = 0  # Adjust if you have price field elsewhere
            OrderItem.objects.create(order=order, product=product, quantity=quantity, unit_price=unit_price)
        order.calculate_totals()
        order.save()
        return order

# -------------------------------
# Custom Request Serializer
# -------------------------------
class CustomRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomRequest
        fields = [
            'id', 'requester_name', 'requester_email', 'requester_phone',
            'reference_image', 'description', 'price_estimate', 'deposit_amount',
            'amount_paid', 'status', 'estimated_finish_date', 'created_at'
        ]
        read_only_fields = ['deposit_amount', 'amount_paid', 'status', 'created_at']

    def create(self, validated_data):
        cr = super().create(validated_data)
        if cr.price_estimate:
            cr.calculate_deposit()
            cr.save()
        return cr

# -------------------------------
# Payment Transaction Serializer
# -------------------------------
class PaymentTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentTransaction
        fields = ['id', 'order', 'custom_request', 'amount', 'method', 'provider_reference', 'created_at']
        read_only_fields = ['created_at']
