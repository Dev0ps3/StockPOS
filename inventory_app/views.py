from django.shortcuts import render

from product_app.models import Product
from .models import StockMovement


def inventory(request):
    products = Product.objects.select_related('supplier').order_by('product_name')
    movements = StockMovement.objects.select_related('product').order_by('-date_created')

    total_products = products.count()
    total_units = sum(product.stock_quantity for product in products)
    low_stock = sum(
        1 for product in products
        if 0 < product.stock_quantity <= 10
    )
    out_of_stock = sum(
        1 for product in products
        if product.stock_quantity == 0
    )

    context = {
        'products': products,
        'movements': movements,
        'total_products': total_products,
        'total_units': total_units,
        'low_stock': low_stock,
        'out_of_stock': out_of_stock,
    }

    return render(
        request,
        'inventory/inventory.html',
        context
    )