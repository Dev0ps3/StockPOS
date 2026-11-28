from django.urls import path
from . import views

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('add/', views.add_product, name='add_product'),
    path('edit/<int:id>/', views.edit_product, name='edit_product'),

    path(
        'archive/<int:id>/',
        views.archive_product,
        name='archive_product'
    ),

    path(
        'restore/<int:id>/',
        views.restore_product,
        name='restore_product'
    ),
]