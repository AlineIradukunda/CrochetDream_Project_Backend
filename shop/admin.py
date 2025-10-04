from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, VideoTutorial, Order, OrderItem, CustomRequest, PaymentTransaction

# -------------------------------
# Category Admin
# -------------------------------
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}

# -------------------------------
# Product Admin
# -------------------------------
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'image_tag')  # Display image preview
    readonly_fields = ('image_tag',)

    def image_tag(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 100px; height:auto;" />', obj.image.url)
        return "-"
    image_tag.short_description = 'Image Preview'

# -------------------------------
# Video Tutorial Admin
# -------------------------------
admin.site.register(VideoTutorial)

# -------------------------------
# Order Admin
# -------------------------------
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    inlines = [OrderItemInline]
    readonly_fields = ('total_amount','deposit_amount','amount_paid')

# -------------------------------
# Custom Request Admin
# -------------------------------
@admin.register(CustomRequest)
class CustomRequestAdmin(admin.ModelAdmin):
    list_display = ('requester_name','price_estimate','status')

# -------------------------------
# Payment Transaction Admin
# -------------------------------
@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ('id','amount','method','created_at')
