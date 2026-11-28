from decimal import Decimal
import calendar

from django.db.models import (
    Count,
    F,
    Sum,
    DecimalField,
    ExpressionWrapper,
)
from django.db.models.functions import TruncMonth
from django.shortcuts import render, redirect 
from django.contrib import messages
from django.utils import timezone

from accounts_app.permissions import is_admin

from product_app.models import Product
from sales_app.models import Sale, SaleItem
from purchase_order_app.models import PurchaseOrder


def reports(request):

    if not is_admin(request.user):
        messages.warning(
        request,
        'You are not authorized to access this page. '
        'This section is available to Administrators only.'
    )
        return redirect('dashboard')
    current_year = timezone.now().year

    # =========================================================
    # SALES REPORT
    # =========================================================

    sales = Sale.objects.filter(
        sale_date__year=current_year
    )

    sale_items = SaleItem.objects.filter(
        sale__sale_date__year=current_year
    ).select_related(
        'sale',
        'product'
    )

    # ---------------------------------------------------------
    # Gross Sales
    # ---------------------------------------------------------

    gross_sales = (
        sale_items
        .aggregate(
            total=Sum(
                ExpressionWrapper(
                    F('unit_price') * F('quantity'),
                    output_field=DecimalField(
                        max_digits=12,
                        decimal_places=2
                    )
                )
            )
        )['total']
        or Decimal('0.00')
    )

    # ---------------------------------------------------------
    # Net Sales
    # ---------------------------------------------------------

    net_sales = (
        sales
        .aggregate(
            total=Sum('items__unit_price')
        )['total']
        or Decimal('0.00')
    )

    # Calculate net sales safely from each sale.
    net_sales = sum(
        sale.grand_total
        for sale in sales
    )

    # ---------------------------------------------------------
    # Cost of Goods Sold
    # ---------------------------------------------------------

    cost_of_goods = (
        sale_items
        .aggregate(
            total=Sum(
                ExpressionWrapper(
                    F('product__cost_price') * F('quantity'),
                    output_field=DecimalField(
                        max_digits=12,
                        decimal_places=2
                    )
                )
            )
        )['total']
        or Decimal('0.00')
    )

    # ---------------------------------------------------------
    # Gross Profit
    # ---------------------------------------------------------

    gross_profit = (
        net_sales
        - cost_of_goods
    )

    # ---------------------------------------------------------
    # Monthly Sales
    # ---------------------------------------------------------

    monthly_sales_queryset = (
        sale_items
        .annotate(
            month=TruncMonth('sale__sale_date')
        )
        .values('month')
        .annotate(
            total=Sum(
                ExpressionWrapper(
                    F('unit_price') * F('quantity'),
                    output_field=DecimalField(
                        max_digits=12,
                        decimal_places=2
                    )
                )
            )
        )
        .order_by('month')
    )

    monthly_sales_map = {
        item['month'].month: item['total']
        for item in monthly_sales_queryset
    }

    monthly_sales = []

    for month_number in range(1, 13):
        monthly_sales.append({
            'month': calendar.month_abbr[month_number],
            'label': timezone.datetime(
                current_year,
                month_number,
                1
            ).strftime('%b'),
            'value': monthly_sales_map.get(
                month_number,
                Decimal('0.00')
            ),
        })

    # ---------------------------------------------------------
    # Top Selling Products
    # ---------------------------------------------------------

    top_products_queryset = (
        sale_items
        .values(
            'product__id',
            'product__product_name',
            'product__category'
        )
        .annotate(
            quantity_sold=Sum('quantity'),
            revenue=Sum(
                ExpressionWrapper(
                    F('unit_price') * F('quantity'),
                    output_field=DecimalField(
                        max_digits=12,
                        decimal_places=2
                    )
                )
            )
        )
        .order_by('-quantity_sold')[:10]
    )

    top_products = []

    for index, item in enumerate(
        top_products_queryset,
        start=1
    ):
        top_products.append({
            'rank': index,
            'product_name': item[
                'product__product_name'
            ],
            'category': item[
                'product__category'
            ],
            'quantity_sold': item[
                'quantity_sold'
            ],
            'revenue': item[
                'revenue'
            ] or Decimal('0.00'),
        })

    # =========================================================
    # INVENTORY REPORT
    # =========================================================

    products = Product.objects.select_related(
        'supplier'
    )

    total_products = products.count()

    total_units = sum(
        product.stock_quantity
        for product in products
    )

    low_stock = sum(
        1
        for product in products
        if 0 < product.stock_quantity <= 10
    )

    out_of_stock = sum(
        1
        for product in products
        if product.stock_quantity == 0
    )

    inventory_cost = sum(
        (
            product.stock_quantity
            * product.cost_price
        )
        for product in products
    )

    # ---------------------------------------------------------
    # Inventory by Category
    # ---------------------------------------------------------

    inventory_categories = []

    category_names = (
        Product.objects
        .values_list(
            'category',
            flat=True
        )
        .distinct()
        .order_by('category')
    )

    for category in category_names:

        category_products = products.filter(
            category=category
        )

        category_units = sum(
            product.stock_quantity
            for product in category_products
        )

        category_cost = sum(
            (
                product.stock_quantity
                * product.cost_price
            )
            for product in category_products
        )

        inventory_categories.append({
            'category': category,
            'products': category_products.count(),
            'units': category_units,
            'cost': category_cost,
        })

    # =========================================================
    # PURCHASE TRANSACTION REPORT
    # =========================================================

    purchase_orders = (
        PurchaseOrder.objects
        .select_related('supplier')
        .prefetch_related('items')
        .order_by('-order_date')
    )

    purchase_status_counts = {
        'Pending': 0,
        'Partial': 0,
        'Delivered': 0,
        'Cancelled': 0,
    }

    purchase_transactions = []

    total_purchase_value = Decimal('0.00')

    for purchase_order in purchase_orders:

        items = list(
            purchase_order.items.all()
        )

        # Determine PO status using the existing
        # item delivery statuses.

        if not items:
            status = 'Pending'

        elif all(
            item.delivery_status == 'Delivered'
            for item in items
        ):
            status = 'Delivered'

        elif all(
            item.delivery_status == 'Cancelled'
            for item in items
        ):
            status = 'Cancelled'

        elif all(
            item.delivery_status == 'Pending'
            for item in items
        ):
            status = 'Pending'

        else:
            status = 'Partial'

        purchase_status_counts[status] += 1

        item_count = sum(
            item.quantity
            for item in items
        )

        purchase_value = sum(
            (
                item.quantity
                * item.product.cost_price
            )
            for item in items
        )

        total_purchase_value += purchase_value

        purchase_transactions.append({
            'po_number': (
                purchase_order.purchase_orderID
            ),
            'supplier': (
                purchase_order
                .supplier
                .supplier_name
            ),
            'order_date': (
                purchase_order.order_date
            ),
            'item_count': item_count,
            'status': status,
            'value': purchase_value,
        })

    # =========================================================
    # CONTEXT
    # =========================================================

    context = {
        # General
        'current_year': current_year,

        # Sales
        'gross_sales': gross_sales,
        'net_sales': net_sales,
        'cost_of_goods': cost_of_goods,
        'gross_profit': gross_profit,
        'monthly_sales': monthly_sales,
        'top_products': top_products,

        # Inventory
        'total_products': total_products,
        'total_units': total_units,
        'low_stock': low_stock,
        'out_of_stock': out_of_stock,
        'inventory_cost': inventory_cost,
        'inventory_categories': inventory_categories,

        # Purchases
        'purchase_status_counts': purchase_status_counts,
        'purchase_transactions': purchase_transactions,
        'total_purchase_orders': purchase_orders.count(),
        'total_purchase_value': total_purchase_value,
    }

    return render(
        request,
        'reports/reports.html',
        context
    )