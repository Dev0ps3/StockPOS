from django.db import models
from product_app.models import Product


class StockMovement(models.Model):
    MOVEMENT_TYPE_CHOICES = [
        ('IN', 'IN'),
        ('OUT', 'OUT'),
    ]

    SOURCE_CHOICES = [
        ('PO Delivery', 'PO Delivery'),
        ('POS Sale', 'POS Sale'),
    ]

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='stock_movements'
    )
    movement_type = models.CharField(
        max_length=10,
        choices=MOVEMENT_TYPE_CHOICES
    )
    quantity = models.PositiveIntegerField()
    stock_before = models.PositiveIntegerField()
    stock_after = models.PositiveIntegerField()
    source = models.CharField(
        max_length=20,
        choices=SOURCE_CHOICES
    )
    date_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.product_name} - {self.movement_type} - {self.quantity}"