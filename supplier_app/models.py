from django.db import models

class Supplier(models.Model):
    supplier_name = models.CharField(max_length=100)
    contact = models.CharField(max_length=50)
    address = models.TextField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.supplier_name