from django.contrib import admin
from .models import Category, Product, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'category',
        'price',
        'old_price',
        'stock',
        'is_new',
        'is_featured',
        'is_active',
        'is_bestseller',
    )

    list_filter = (
        'category',
        'is_new',
        'is_featured',
        'is_active',
        'is_bestseller',
    )

    search_fields = ('name', 'description', 'color')

    prepopulated_fields = {'slug': ('name',)}

    list_editable = ('price', 'stock', 'is_active')

    list_per_page = 20


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'phone', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'phone', 'address')
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'size', 'price')
    search_fields = ('product__name',)


admin.site.site_header = 'KEF Clothing Administration'
admin.site.site_title = 'KEF Clothing Admin'
admin.site.index_title = 'Дэлгүүрийн удирдлагын систем'