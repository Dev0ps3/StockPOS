from django.db import models
from supplier_app.models import Supplier

class Product(models.Model):

    productID = models.CharField(
    max_length=50,
    unique=True,
    blank=True
    )

    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE
    )

    product_name = models.CharField(max_length=100)

    CATEGORY_CHOICES = [
        ('Cement', 'Cement'),
        ('Steel', 'Steel'),
        ('Paint', 'Paint'),
        ('Plumbing', 'Plumbing'),
        ('Electrical', 'Electrical'),
        ('Tools', 'Tools'),
        ('Lumber', 'Lumber'),
        ('Hardware Accessories', 'Hardware Accessories'),
    ]

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    UNIT_CHOICES = [
        ('Pieces', 'Pieces'),
        ('Kilograms', 'Kilograms'),
        ('Grams', 'Grams'),
        ('Liters', 'Liters'),
        ('Milliliters', 'Milliliters'),
        ('Box', 'Box'),
        ('Pack', 'Pack'),
        ('Set', 'Set'),
        ('Sack', 'Sack'),
        ('Can', 'Can'),
        ('Meter', 'Meter'),
        ('Feet', 'Feet'),
    ]

    unit = models.CharField(
        max_length=20,
        choices=UNIT_CHOICES
    )

    cost_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    selling_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    stock_quantity = models.IntegerField()
    
    is_active = models.BooleanField(default=True)

    date_added = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.productID:
            last_product = Product.objects.order_by('id').last()

            if last_product:
                last_id = int(last_product.productID.replace('PROD', ''))
                new_id = last_id + 1
            else:
                new_id = 1

            self.productID = f'PROD{new_id:03d}'

        super().save(*args, **kwargs)

    def __str__(self):
        return self.product_name