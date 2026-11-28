from django.contrib import admin

from .models import PurchaseOrder, PurchaseOrderItem


class PurchaseOrderItemInline(admin.TabularInline):

    model = PurchaseOrderItem

    extra = 0

    readonly_fields = (
        'delivery_status',
    )


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):

    list_display = (
        'purchase_orderID',
        'supplier',
        'order_date',
    )

    readonly_fields = (
        'purchase_orderID',
        'order_date',
    )

    list_filter = (
        'supplier',
        'order_date',
    )

    search_fields = (
        'purchase_orderID',
        'supplier__supplier_name',
    )

    inlines = (
        PurchaseOrderItemInline,
    )


@admin.register(PurchaseOrderItem)
class PurchaseOrderItemAdmin(admin.ModelAdmin):

    list_display = (
        'purchase_order',
        'product',
        'quantity',
        'delivery_status',
    )

    list_filter = (
        'delivery_status',
        'purchase_order__supplier',
    )

    search_fields = (
        'purchase_order__purchase_orderID',
        'product__product_name',
    )