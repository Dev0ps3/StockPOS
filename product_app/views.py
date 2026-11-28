from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse

from .models import Product
from supplier_app.models import Supplier
from accounts_app.permissions import is_admin


def product_list(request):
    products = Product.objects.filter(is_active=True)
    archived_products = Product.objects.filter(is_active=False)
    suppliers = Supplier.objects.all()

    context = {
        'products': products,
        'archived_products': archived_products,
        'suppliers': suppliers,
        'categories': Product.CATEGORY_CHOICES,
        'units': Product.UNIT_CHOICES,
    }

    return render(request, 'product/product_list.html', context)


def add_product(request):
    if not is_admin(request.user):
        return redirect('product_list')

    suppliers = Supplier.objects.all()

    if request.method == 'POST':
        supplier = Supplier.objects.get(
            id=request.POST.get('supplier')
        )

        Product.objects.create(
            supplier=supplier,
            product_name=request.POST.get('product_name'),
            category=request.POST.get('category'),
            unit=request.POST.get('unit'),
            cost_price=request.POST.get('cost_price'),
            selling_price=request.POST.get('selling_price'),
            stock_quantity=request.POST.get('stock_quantity')
        )

        return redirect('product_list')

    context = {
        'suppliers': suppliers,
        'categories': Product.CATEGORY_CHOICES,
        'units': Product.UNIT_CHOICES,
    }

    return render(request, 'product/add_product.html', context)


def edit_product(request, id):
    if not is_admin(request.user):
        return redirect('product_list')

    product = get_object_or_404(Product, id=id)
    suppliers = Supplier.objects.all()

    if request.method == 'POST':
        product.supplier = Supplier.objects.get(
            id=request.POST.get('supplier')
        )
        product.product_name = request.POST.get('product_name')
        product.category = request.POST.get('category')
        product.unit = request.POST.get('unit')
        product.cost_price = request.POST.get('cost_price')
        product.selling_price = request.POST.get('selling_price')
        product.stock_quantity = request.POST.get('stock_quantity')

        product.save()

        return redirect('product_list')

    context = {
        'product': product,
        'suppliers': suppliers,
        'categories': Product.CATEGORY_CHOICES,
        'units': Product.UNIT_CHOICES,
    }

    return render(request, 'product/edit_product.html', context)


def archive_product(request, id):
    if not is_admin(request.user):
        return JsonResponse({
            'success': False,
            'message': 'You do not have permission to archive products.'
        }, status=403)

    if request.method == 'POST':
        product = get_object_or_404(Product, id=id)

        product.is_active = False
        product.save()

        return redirect('product_list')

    return JsonResponse({
        'success': False,
        'message': 'Invalid request.'
    }, status=400)


def restore_product(request, id):
    if not is_admin(request.user):
        return redirect('product_list')

    if request.method == 'POST':
        product = get_object_or_404(Product, id=id)

        product.is_active = True
        product.save()

        return redirect('product_list')

    return redirect('product_list')