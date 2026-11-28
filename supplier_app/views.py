from django.shortcuts import render, redirect, get_object_or_404

from .models import Supplier


def supplier_list(request):
    suppliers = Supplier.objects.all()

    context = {
        'suppliers': suppliers,
    }

    return render(
        request,
        'supplier/supplier_list.html',
        context
    )


def add_supplier(request):
    if request.method == 'POST':
        supplier_name = request.POST.get('supplier_name')
        contact = request.POST.get('contact')
        address = request.POST.get('address')

        Supplier.objects.create(
            supplier_name=supplier_name,
            contact=contact,
            address=address
        )

        return redirect('supplier_list')

    return render(
        request,
        'supplier/add_supplier.html'
    )


def edit_supplier(request, id):
    supplier = get_object_or_404(Supplier, id=id)

    if request.method == 'POST':
        supplier.supplier_name = request.POST.get('supplier_name')
        supplier.contact = request.POST.get('contact')
        supplier.address = request.POST.get('address')

        supplier.save()

        return redirect('supplier_list')

    context = {
        'supplier': supplier,
    }

    return render(
        request,
        'supplier/edit_supplier.html',
        context
    )
