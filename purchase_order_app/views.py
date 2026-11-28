from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from accounts_app.permissions import is_admin

from .models import PurchaseOrder, PurchaseOrderItem
from supplier_app.models import Supplier
from product_app.models import Product
from inventory_app.models import StockMovement


# =========================================================
# PURCHASE ORDERS
# =========================================================

def purchase_order_list(request):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    purchase_orders = (
        PurchaseOrder.objects
        .select_related('supplier')
        .prefetch_related(
            'items__product'
        )
        .order_by('-order_date')
    )

    suppliers = Supplier.objects.all().order_by(
        'supplier_name'
    )

    context = {
        'purchase_orders': purchase_orders,
        'suppliers': suppliers,
    }

    return render(
        request,
        'purchase_order/purchase_order_list.html',
        context
    )


def add_purchase_order(request):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    suppliers = Supplier.objects.all()

    if request.method == 'POST':

        supplier_id = request.POST.get('supplier')

        supplier = get_object_or_404(
            Supplier,
            id=supplier_id
        )

        purchase_order = PurchaseOrder.objects.create(
            supplier=supplier
        )

        product_ids = request.POST.getlist('product')
        quantities = request.POST.getlist('quantity')

        for product_id, quantity in zip(
            product_ids,
            quantities
        ):

            if product_id and quantity:

                product = get_object_or_404(
                    Product,
                    id=product_id,
                    supplier=supplier,
                    is_active=True
                )

                PurchaseOrderItem.objects.create(
                    purchase_order=purchase_order,
                    product=product,
                    quantity=int(quantity)
                )

        return redirect(
            'purchase_order_detail',
            id=purchase_order.id
        )

    context = {
        'suppliers': suppliers,
    }

    return render(
        request,
        'purchase_order/add_purchase_order.html',
        context
    )


def purchase_order_detail(request, id):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    purchase_order = get_object_or_404(
        PurchaseOrder,
        id=id
    )

    items = purchase_order.items.select_related(
        'product'
    )

    context = {
        'purchase_order': purchase_order,
        'items': items,
    }

    return render(
        request,
        'purchase_order/purchase_order_detail.html',
        context
    )

def add_purchase_order_item(request, po_id):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    purchase_order = get_object_or_404(
        PurchaseOrder,
        id=po_id
    )

    # Only show products belonging to this PO's supplier
    products = Product.objects.filter(
        supplier=purchase_order.supplier,
        is_active=True
    )

    if request.method == 'POST':

        product_id = request.POST.get('product')
        quantity = request.POST.get('quantity')

        product = get_object_or_404(
            Product,
            id=product_id,
            supplier=purchase_order.supplier,
            is_active=True
        )

        PurchaseOrderItem.objects.create(
            purchase_order=purchase_order,
            product=product,
            quantity=int(quantity)
        )

        return redirect(
            'purchase_order_detail',
            id=purchase_order.id
        )

    context = {
        'purchase_order': purchase_order,
        'products': products,
    }

    return render(
        request,
        'purchase_order/add_purchase_order_item.html',
        context
    )


def products_by_supplier(request, supplier_id):

    products = Product.objects.filter(
        supplier_id=supplier_id,
        is_active=True
    ).order_by('product_name')

    data = {
        'products': [
            {
                'id': product.id,
                'product_name': product.product_name,
            }
            for product in products
        ]
    }

    return JsonResponse(data)


def edit_purchase_order_item(request, item_id):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    item = get_object_or_404(
        PurchaseOrderItem,
        id=item_id
    )

    if request.method == 'POST':

        item.quantity = int(
            request.POST.get('quantity')
        )

        item.save()

        return redirect(
            'purchase_order_detail',
            id=item.purchase_order.id
        )

    context = {
        'item': item,
    }

    return render(
        request,
        'purchase_order/edit_purchase_order_item.html',
        context
    )


def delete_purchase_order_item(request, item_id):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    item = get_object_or_404(
        PurchaseOrderItem,
        id=item_id
    )

    purchase_order = item.purchase_order

    if request.method == 'POST':

        item.delete()

        return redirect(
            'purchase_order_detail',
            id=purchase_order.id
        )

    context = {
        'item': item,
    }

    return render(
        request,
        'purchase_order/delete_purchase_order_item.html',
        context
    )


def delete_purchase_order(request, id):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    purchase_order = get_object_or_404(
        PurchaseOrder,
        id=id
    )

    if request.method == 'POST':

        purchase_order.delete()

        return redirect(
            'purchase_order_list'
        )

    context = {
        'purchase_order': purchase_order
    }

    return render(
        request,
        'purchase_order/delete_purchase_order.html',
        context
    )


# =========================================================
# DELIVERY
# =========================================================

def delivery_list(request):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    purchase_orders = PurchaseOrder.objects.all().prefetch_related(
        'items'
    ).order_by(
        '-order_date'
    )

    for purchase_order in purchase_orders:

        items = list(purchase_order.items.all())

        if not items:
            purchase_order.delivery_status = "Pending"

        elif all(
            item.delivery_status == "Delivered"
            for item in items
        ):
            purchase_order.delivery_status = "Delivered"

        elif all(
            item.delivery_status == "Cancelled"
            for item in items
        ):
            purchase_order.delivery_status = "Cancelled"

        elif all(
            item.delivery_status == "Pending"
            for item in items
        ):
            purchase_order.delivery_status = "Pending"

        else:
            purchase_order.delivery_status = "Partial"

    context = {
        'purchase_orders': purchase_orders,
    }

    return render(
        request,
        'delivery/delivery_list.html',
        context
    )


def delivery_detail(request, id):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    purchase_order = get_object_or_404(
        PurchaseOrder,
        id=id
    )

    items = purchase_order.items.select_related(
        'product'
    )

    for item in items:

        item.remaining_quantity = (
            item.quantity
            - item.delivered_quantity
        )

    context = {
        'purchase_order': purchase_order,
        'items': items,
    }

    return render(
        request,
        'delivery/delivery_detail.html',
        context
    )


def update_delivery_status(request, item_id):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    item = get_object_or_404(
        PurchaseOrderItem,
        id=item_id
    )

    if request.method == 'POST':

        new_status = request.POST.get(
            'delivery_status'
        )

        valid_statuses = [
            'Pending',
            'Partial',
            'Delivered',
            'Cancelled'
        ]

        if new_status not in valid_statuses:
            return redirect(
                'delivery_detail',
                id=item.purchase_order.id
            )

        # =====================================================
        # CANCELLED
        # =====================================================

        if new_status == 'Cancelled':

            item.delivery_status = 'Cancelled'

            item.save()

            return redirect(
                'delivery_detail',
                id=item.purchase_order.id
            )


        # =====================================================
        # PENDING
        # =====================================================

        if new_status == 'Pending':

            item.delivery_status = 'Pending'

            item.save()

            return redirect(
                'delivery_detail',
                id=item.purchase_order.id
            )


        # =====================================================
        # PARTIAL DELIVERY
        # =====================================================

        if new_status == 'Partial':

            delivered_quantity = int(
                request.POST.get(
                    'delivered_quantity',
                    0
                )
            )

            # Delivered quantity cannot be negative
            if delivered_quantity < 0:
                delivered_quantity = 0

            # Cannot receive more than ordered
            if delivered_quantity > item.quantity:
                delivered_quantity = item.quantity

            # Calculate only the NEW quantity received
            newly_delivered = (
                delivered_quantity
                - item.delivered_quantity
            )

            if newly_delivered > 0:

                product = item.product

                # Record stock before the delivery
                stock_before = product.stock_quantity

                # Add the newly delivered quantity
                product.stock_quantity += newly_delivered

                # Record stock after the delivery
                stock_after = product.stock_quantity

                product.save()

                # Create inventory movement history
                StockMovement.objects.create(
                    product=product,
                    movement_type='IN',
                    quantity=newly_delivered,
                    stock_before=stock_before,
                    stock_after=stock_after,
                    source='PO Delivery'
                )

            item.delivered_quantity = delivered_quantity

            # If everything has arrived,
            # automatically mark it Delivered.
            if delivered_quantity == item.quantity:

                item.delivery_status = 'Delivered'

            else:

                item.delivery_status = 'Partial'

            item.save()

            return redirect(
                'delivery_detail',
                id=item.purchase_order.id
            )


        # =====================================================
        # DELIVERED
        # =====================================================

        if new_status == 'Delivered':

            # Only add the quantity that has not
            # already been added to stock.

            remaining_quantity = (
                item.quantity
                - item.delivered_quantity
            )

            if remaining_quantity > 0:

                product = item.product

                # Record stock before the delivery
                stock_before = product.stock_quantity

                # Add the remaining quantity
                product.stock_quantity += remaining_quantity

                # Record stock after the delivery
                stock_after = product.stock_quantity

                product.save()

                # Create inventory movement history
                StockMovement.objects.create(
                    product=product,
                    movement_type='IN',
                    quantity=remaining_quantity,
                    stock_before=stock_before,
                    stock_after=stock_after,
                    source='PO Delivery'
                )

            item.delivered_quantity = item.quantity

            item.delivery_status = 'Delivered'

            item.save()

    return redirect(
        'delivery_detail',
        id=item.purchase_order.id
    )