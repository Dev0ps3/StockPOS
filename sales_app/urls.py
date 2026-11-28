from django.urls import path

from . import views


urlpatterns = [

    path(
        '',
        views.sales_pos,
        name='sales_pos'
    ),

    path(
        'product-info/<int:product_id>/',
        views.product_info,
        name='product_info'
    ),

    path(
        'process-sale/',
        views.process_sale,
        name='process_sale'
    ),

    path(
        'deliveries/',
        views.customer_deliveries,
        name='customer_deliveries'
    ),

    path(
        'deliveries/<int:delivery_id>/status/',
        views.update_delivery_status,
        name='update_delivery_status'
    ),

]