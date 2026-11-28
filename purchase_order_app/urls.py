from django.urls import path
from . import views


urlpatterns = [

    # =========================================================
    # PURCHASE ORDERS
    # =========================================================

    path(
        '',
        views.purchase_order_list,
        name='purchase_order_list'
    ),

    path(
        'add/',
        views.add_purchase_order,
        name='add_purchase_order'
    ),

    # IMPORTANT:
    # This must be ABOVE <int:id>/ so Django does not
    # try to interpret "products-by-supplier" as an ID.
    path(
        'products-by-supplier/<int:supplier_id>/',
        views.products_by_supplier,
        name='products_by_supplier'
    ),

    path(
        '<int:id>/',
        views.purchase_order_detail,
        name='purchase_order_detail'
    ),

    path(
        '<int:po_id>/add-product/',
        views.add_purchase_order_item,
        name='add_purchase_order_item'
    ),

    path(
        'item/<int:item_id>/edit/',
        views.edit_purchase_order_item,
        name='edit_purchase_order_item'
    ),

    path(
        'item/<int:item_id>/delete/',
        views.delete_purchase_order_item,
        name='delete_purchase_order_item'
    ),

    path(
        '<int:id>/delete/',
        views.delete_purchase_order,
        name='delete_purchase_order'
    ),


    # =========================================================
    # DELIVERY
    # =========================================================

    path(
        'delivery/',
        views.delivery_list,
        name='delivery_list'
    ),

    path(
        'delivery/<int:id>/',
        views.delivery_detail,
        name='delivery_detail'
    ),

    path(
        'delivery/update/<int:item_id>/',
        views.update_delivery_status,
        name='update_delivery_status'
    ),

]