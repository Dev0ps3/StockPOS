from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_time
from django.contrib import messages
from accounts_app.permissions import is_admin

from .models import Customer, Delivery, Sale, SaleItem
from product_app.models import Product


def sales_pos(request):
    products = Product.objects.filter(is_active=True).order_by('product_name')

    deliveries = (
        Delivery.objects
        .select_related('sale', 'customer')
        .order_by('-date_created')
    )

    return render(
        request,
        'sales/pos.html',
        {
            'products': products,
            'deliveries': deliveries,
        }
    )


def product_info(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    return JsonResponse({
        'id': product.id,
        'product_name': product.product_name,
        'unit_price': float(product.selling_price),
        'stock_quantity': product.stock_quantity,
    })


def process_sale(request):
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'error': 'Invalid request method.'
        }, status=405)

    customer_name = request.POST.get('customer_name', '').strip()
    if not customer_name:
        customer_name = 'Walk-in Customer'

    amount_received_raw = request.POST.get('amount_received', '0').strip()
    payment_method = request.POST.get('payment_method', '').strip()
    discount_raw = request.POST.get('discount', '0').strip()

    delivery_customer_name = request.POST.get('delivery_customer_name', '').strip()
    delivery_contact_number = request.POST.get('delivery_contact_number', '').strip()
    delivery_address = request.POST.get('delivery_address', '').strip()
    delivery_date = request.POST.get('delivery_date', '').strip()
    delivery_time = request.POST.get('delivery_time', '').strip()
    delivery_notes = request.POST.get('delivery_notes', '').strip()

    has_delivery_data = any([
        delivery_customer_name,
        delivery_contact_number,
        delivery_address,
        delivery_date,
        delivery_time,
        delivery_notes,
    ])

    preferred_delivery_date = None
    preferred_delivery_time = None

    if has_delivery_data:
        if not delivery_customer_name:
            return JsonResponse({'success': False, 'error': 'Please enter the delivery customer name.'}, status=400)
        if not delivery_contact_number:
            return JsonResponse({'success': False, 'error': 'Please enter the delivery contact number.'}, status=400)
        if not delivery_address:
            return JsonResponse({'success': False, 'error': 'Please enter the delivery address.'}, status=400)
        if not delivery_date:
            return JsonResponse({'success': False, 'error': 'Please select a delivery date.'}, status=400)
        if not delivery_time:
            return JsonResponse({'success': False, 'error': 'Please select a delivery time.'}, status=400)

        preferred_delivery_date = parse_date(delivery_date)
        preferred_delivery_time = parse_time(delivery_time)

        if not preferred_delivery_date:
            return JsonResponse({'success': False, 'error': 'Invalid delivery date.'}, status=400)
        if not preferred_delivery_time:
            return JsonResponse({'success': False, 'error': 'Invalid delivery time.'}, status=400)

    product_ids = request.POST.getlist('product')
    quantities = request.POST.getlist('quantity')

    valid_payment_methods = {'Cash'}

    if payment_method not in valid_payment_methods:
        return JsonResponse({'success': False, 'error': 'Only cash payment is accepted.'}, status=400)

    try:
        amount_received = Decimal(amount_received_raw)
    except (InvalidOperation, TypeError):
        return JsonResponse({'success': False, 'error': 'Invalid amount received.'}, status=400)

    if amount_received < Decimal('0'):
        return JsonResponse({'success': False, 'error': 'Amount received cannot be negative.'}, status=400)

    amount_received = amount_received.quantize(Decimal('0.01'))

    try:
        discount = Decimal(discount_raw)
    except (InvalidOperation, TypeError):
        return JsonResponse({'success': False, 'error': 'Invalid discount value.'}, status=400)

    if discount < Decimal('0'):
        discount = Decimal('0')
    if discount > Decimal('100'):
        discount = Decimal('100')

    discount = discount.quantize(Decimal('0.01'))

    if not product_ids:
        return JsonResponse({'success': False, 'error': 'Your cart is empty.'}, status=400)

    if len(product_ids) != len(quantities):
        return JsonResponse({'success': False, 'error': 'Invalid cart data.'}, status=400)

    requested_items = {}

    for product_id, quantity_raw in zip(product_ids, quantities):
        if not product_id:
            continue

        try:
            quantity = int(quantity_raw)
        except (ValueError, TypeError):
            return JsonResponse({'success': False, 'error': 'Invalid product quantity.'}, status=400)

        if quantity <= 0:
            return JsonResponse({'success': False, 'error': 'Quantity must be greater than zero.'}, status=400)

        requested_items[product_id] = requested_items.get(product_id, 0) + quantity

    if not requested_items:
        return JsonResponse({'success': False, 'error': 'Your cart is empty.'}, status=400)

    with transaction.atomic():
        locked_products = (
            Product.objects
            .select_for_update()
            .filter(
                id__in=requested_items.keys(),
                is_active=True
            )
        )

        products_by_id = {
            str(product.id): product
            for product in locked_products
        }

        if len(products_by_id) != len(requested_items):
            return JsonResponse({
                'success': False,
                'error': 'One or more selected products no longer exist.'
            }, status=400)

        validated_items = []

        for product_id, quantity in requested_items.items():
            product = products_by_id.get(str(product_id))

            if product.stock_quantity < quantity:
                return JsonResponse({
                    'success': False,
                    'error': (
                        f'Not enough stock for {product.product_name}. '
                        f'Available stock: {product.stock_quantity}.'
                    )
                }, status=400)

            validated_items.append((product, quantity))

        subtotal = sum(
            product.selling_price * quantity
            for product, quantity in validated_items
        )

        discount_amount = subtotal * (discount / Decimal('100'))
        grand_total = subtotal - discount_amount

        if payment_method == 'Cash' and amount_received < grand_total:
            return JsonResponse({
                'success': False,
                'error': f'Insufficient payment. Amount due: ₱{grand_total:.2f}.'
            }, status=400)

        sale = Sale.objects.create(
            customer_name=customer_name,
            payment_method=payment_method,
            discount=discount,
        )

        for product, quantity in validated_items:
            SaleItem.objects.create(
                sale=sale,
                product=product,
                quantity=quantity,
                unit_price=product.selling_price
            )

            product.stock_quantity -= quantity
            product.save(update_fields=['stock_quantity'])

        subtotal = sale.subtotal
        discount_amount = sale.discount_amount
        grand_total = sale.grand_total

        if payment_method == 'Cash':
            change_amount = amount_received - grand_total
        else:
            amount_received = grand_total
            change_amount = Decimal('0.00')

        sale.amount_received = amount_received
        sale.change_amount = change_amount
        sale.save(update_fields=['amount_received', 'change_amount'])

        delivery_data = None

        if has_delivery_data:
            customer, created = Customer.objects.get_or_create(
                full_name=delivery_customer_name,
                contact_number=delivery_contact_number,
                defaults={'address': delivery_address}
            )

            if customer.address != delivery_address:
                customer.address = delivery_address
                customer.save(update_fields=['address', 'date_updated'])

            delivery = Delivery.objects.create(
                sale=sale,
                customer=customer,
                delivery_address=delivery_address,
                contact_number=delivery_contact_number,
                preferred_delivery_date=preferred_delivery_date,
                preferred_delivery_time=preferred_delivery_time,
                delivery_notes=delivery_notes
            )

            delivery_data = {
                'customer_name': customer.full_name,
                'contact_number': delivery.contact_number,
                'address': delivery.delivery_address,
                'date': (
                    delivery.preferred_delivery_date.strftime('%b %d, %Y')
                    if delivery.preferred_delivery_date else '—'
                ),
                'time': (
                    delivery.preferred_delivery_time.strftime('%I:%M %p')
                    if delivery.preferred_delivery_time else '—'
                ),
                'notes': delivery.delivery_notes or '—'
            }

    return JsonResponse({
        'success': True,
        'transactionID': sale.transactionID,
        'customer_name': sale.customer_name,
        'payment_method': sale.payment_method,
        'sale_date': sale.sale_date.strftime('%b %d, %Y, %I:%M %p'),
        'subtotal': float(subtotal),
        'discount': float(sale.discount),
        'discount_amount': float(discount_amount),
        'grand_total': float(grand_total),
        'delivery': delivery_data,
        'items': [
            {
                'product_name': item.product.product_name,
                'quantity': item.quantity,
                'unit_price': float(item.unit_price),
                'subtotal': float(item.subtotal),
            }
            for item in sale.items.select_related('product')
        ]
    })


def customer_deliveries(request):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    deliveries = (
        Delivery.objects
        .select_related('sale', 'customer')
        .order_by('-date_created')
    )

    return render(
        request,
        'sales/deliveries.html',
        {
            'deliveries': deliveries,
            'is_admin': True,
        }
    )


def update_delivery_status(request, delivery_id):

    if not is_admin(request.user):
        return JsonResponse({
            'success': False,
            'error': 'You are not authorized to change delivery status.'
        }, status=403)

    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'error': 'Invalid request method.'
        }, status=405)

    delivery = get_object_or_404(
        Delivery,
        id=delivery_id
    )

    new_status = request.POST.get(
        'delivery_status',
        ''
    ).strip()

    valid_statuses = {
        'Scheduled',
        'Delivered',
        'Cancelled',
    }

    if new_status not in valid_statuses:
        return JsonResponse({
            'success': False,
            'error': 'Invalid delivery status.'
        }, status=400)

    delivery.delivery_status = new_status

    if new_status == 'Delivered':
        delivery.delivered_at = timezone.now()
    else:
        delivery.delivered_at = None

    delivery.save()

    return JsonResponse({
        'success': True,
        'delivery_id': delivery.id,
        'status': delivery.delivery_status,
        'status_display': delivery.get_delivery_status_display(),
        'delivered_at': (
            delivery.delivered_at.strftime(
                '%b %d, %Y, %I:%M %p'
            )
            if delivery.delivered_at
            else None
        )
    })
