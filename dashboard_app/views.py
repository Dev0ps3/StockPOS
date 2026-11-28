from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from product_app.models import Product
from supplier_app.models import Supplier
from purchase_order_app.models import PurchaseOrderItem
from sales_app.models import Sale


@login_required
def dashboard(request):

    total_products = Product.objects.count()

    total_suppliers = Supplier.objects.count()

    pending_purchase_orders = PurchaseOrderItem.objects.filter(
        delivery_status='Pending'
    ).values('purchase_order').distinct().count()

    low_stock_items = Product.objects.filter(
        stock_quantity__lte=10
    ).count()

    recent_transactions = Sale.objects.order_by('-sale_date')[:5]

    context = {
        'total_products': total_products,
        'total_suppliers': total_suppliers,
        'pending_purchase_orders': pending_purchase_orders,
        'low_stock_items': low_stock_items,
        'recent_transactions': recent_transactions,
    }

    return render(
        request,
        'dashboard/dashboard.html',
        context
    )