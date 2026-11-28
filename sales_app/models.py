from django.conf import settings
from django.db import models

from product_app.models import Product
from django.core.validators import RegexValidator


class Customer(models.Model):

    full_name = models.CharField(
        max_length=100
    )

    contact_number = models.CharField(
    max_length=11,
    validators=[
        RegexValidator(
            regex=r'^09\d{9}$',
            message='Enter a valid Philippine mobile number (e.g. 09123456789).'
        )
    ]
)

    address = models.TextField()

    date_created = models.DateTimeField(
        auto_now_add=True
    )

    date_updated = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.full_name


class Sale(models.Model):

    PAYMENT_METHOD_CHOICES = [
        ('Cash', 'Cash'),
        ('Card', 'Card'),
        ('Check', 'Check'),
    ]

    cashier = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='sales_processed'
    )

    transactionID = models.CharField(
        max_length=20,
        unique=True,
        editable=False
    )

    customer_name = models.CharField(
        max_length=100,
        blank=True
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default='Cash'
    )

    discount = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )

    amount_received = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    change_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    sale_date = models.DateTimeField(
        auto_now_add=True
    )

    def save(self, *args, **kwargs):

        if not self.transactionID:

            last_sale = Sale.objects.order_by('id').last()

            if last_sale:

                last_id = int(
                    last_sale.transactionID.replace('SALE', '')
                )

                new_id = last_id + 1

            else:

                new_id = 1

            self.transactionID = f'SALE{new_id:03d}'

        super().save(*args, **kwargs)

    @property
    def subtotal(self):

        return sum(
            item.subtotal
            for item in self.items.all()
        )

    @property
    def discount_amount(self):

        return self.subtotal * (self.discount / 100)

    @property
    def grand_total(self):

        return self.subtotal - self.discount_amount

    def __str__(self):

        return self.transactionID


class SaleItem(models.Model):

    sale = models.ForeignKey(
        Sale,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )

    quantity = models.PositiveIntegerField()

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    @property
    def subtotal(self):

        return self.quantity * self.unit_price

    def __str__(self):

        return (
            f"{self.sale.transactionID} - "
            f"{self.product.product_name}"
        )


class Delivery(models.Model):

    STATUS_CHOICES = [
        ('Scheduled', 'Scheduled'),
        ('Preparing', 'Preparing'),
        ('Out for Delivery', 'Out for Delivery'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    ]

    sale = models.OneToOneField(
        Sale,
        on_delete=models.CASCADE,
        related_name='delivery'
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name='deliveries'
    )

    delivery_address = models.TextField()

    contact_number = models.CharField(
    max_length=11,
    validators=[
        RegexValidator(
            regex=r'^09\d{9}$',
            message='Enter a valid Philippine mobile number (e.g. 09123456789).'
        )
    ]
)

    preferred_delivery_date = models.DateField()

    preferred_delivery_time = models.TimeField()

    delivery_notes = models.TextField(
        blank=True
    )

    delivery_status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='Scheduled'
    )

    delivered_at = models.DateTimeField(
        null=True,
        blank=True
    )

    date_created = models.DateTimeField(
        auto_now_add=True
    )

    date_updated = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):

        return (
            f"{self.sale.transactionID} - "
            f"{self.customer.full_name}"
        )