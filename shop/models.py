from django.db import models
import uuid
from decimal import Decimal
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = 'categories'
        
    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

class Product(models.Model):
    name = models.CharField(max_length=255)
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    unsplash_id = models.CharField(max_length=100, blank=True, null=True, unique=True) 


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('deposit_paid', 'Deposit paid'),
        ('processing', 'Processing'),
        ('ready', 'Ready for Delivery'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=50)
    delivery_address = models.TextField()
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    deposit_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    free_delivery = models.BooleanField(default=False)
    estimated_delivery_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=40, choices=STATUS_CHOICES, default='pending')

    def calculate_totals(self):
        total = sum(item.quantity * item.unit_price for item in self.items.all())
        self.total_amount = total
        self.deposit_amount = (total * Decimal('0.5')).quantize(Decimal('0.01'))
        return total

    def __str__(self):
        return f"Order {self.id} - {self.customer_name}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product}"

class CustomRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('deposit_paid', 'Deposit paid'),
        ('in_progress', 'In progress'),
        ('ready', 'Ready'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    requester_name = models.CharField(max_length=200)
    requester_email = models.EmailField(blank=True, null=True)
    requester_phone = models.CharField(max_length=50, blank=True, null=True)
    reference_image = models.ImageField(upload_to='custom_requests/')
    description = models.TextField(blank=True)
    price_estimate = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    deposit_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=40, choices=STATUS_CHOICES, default='pending')
    estimated_finish_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def calculate_deposit(self):
        if self.price_estimate:
            self.deposit_amount = (self.price_estimate * Decimal('0.5')).quantize(Decimal('0.01'))
        return self.deposit_amount
        return Decimal('0.00')


    def __str__(self):
        return f"CustomRequest {self.id} - {self.requester_name}"


class PaymentTransaction(models.Model):
    METHOD_CHOICES = [
        ('stripe', 'Stripe'),
        ('momo', 'Mobile Money'),
        ('cod', 'Cash on Delivery'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey('Order', on_delete=models.CASCADE, null=True, blank=True, related_name='payments')
    custom_request = models.ForeignKey('CustomRequest', on_delete=models.CASCADE, null=True, blank=True, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=30, choices=METHOD_CHOICES)
    provider_reference = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        target = self.order if self.order else self.custom_request
        return f"Payment {self.amount} for {target}"

class VideoTutorial(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    video_url = models.URLField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title