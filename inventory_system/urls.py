from django.contrib import admin
from django.urls import path, include
from accounts_app import views as account_views

urlpatterns = [
    path('', include('dashboard_app.urls')),
    path('login/', include('accounts_app.urls')),
    path('users/', account_views.user_list_view, name='user_list'),

    path('suppliers/', include('supplier_app.urls')),
    path('products/', include('product_app.urls')),
    path('purchase-orders/', include('purchase_order_app.urls')),
    path('sales/', include('sales_app.urls')),
    path('inventory/', include('inventory_app.urls')),
    path('reports/', include('reports_app.urls')),
    path('backup/', include('backup_app.urls')),
]