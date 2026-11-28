from django.db import models
from supplier_app.models import Supplier
from product_app.models import Product


class PurchaseOrder(models.Model):

    purchase_orderID = models.CharField(
        max_length=10,
        unique=True,
        editable=False
    )

    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    order_date = models.DateTimeField(
        auto_now_add=True
    )

    def save(self, *args, **kwargs):

        if not self.purchase_orderID:

            last_order = PurchaseOrder.objects.order_by('id').last()

            if last_order:
                last_id = int(
                    last_order.purchase_orderID.replace('PO', '')
                )
                new_id = last_id + 1
            else:
                new_id = 1

            self.purchase_orderID = f'PO{new_id:03d}'

        super().save(*args, **kwargs)

    def __str__(self):
        return self.purchase_orderID


class PurchaseOrderItem(models.Model):

    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )

    quantity = models.PositiveIntegerField()

    delivered_quantity = models.PositiveIntegerField(
        default=0
    )

    DELIVERY_STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Partial', 'Partial'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    ]

    delivery_status = models.CharField(
        max_length=20,
        choices=DELIVERY_STATUS_CHOICES,
        default='Pending'
    )

    def __str__(self):
        return (
            f"{self.purchase_order.purchase_orderID} - "
            f"{self.product.product_name}"
        )