from django.contrib import admin
from .models import Product

class ProductAdmin(admin.ModelAdmin):
    exclude = ('productID',)

admin.site.register(Product, ProductAdmin)