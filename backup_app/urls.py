from django.urls import path
from . import views


urlpatterns = [

    path(
        '',
        views.backup_list,
        name='backup_list'
    ),

    path(
        'create/',
        views.create_backup,
        name='create_backup'
    ),

    path(
        'download/<int:backup_id>/',
        views.download_backup,
        name='download_backup'
    ),

    path(
        'delete/<int:backup_id>/',
        views.delete_backup,
        name='delete_backup'
    ),

]