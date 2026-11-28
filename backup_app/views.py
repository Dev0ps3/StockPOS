import os
import subprocess
import tempfile
import zipfile
from datetime import timedelta

from django.conf import settings
from django.http import JsonResponse, FileResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.contrib import messages
from accounts_app.permissions import is_admin
from .models import Backup


PG_DUMP_PATH = r"C:\Program Files\PostgreSQL\18\bin\pg_dump.exe"


# =========================================================
# DELETE EXPIRED BACKUPS
# =========================================================

def cleanup_expired_backups():
    now = timezone.now()

    expired_backups = Backup.objects.filter(
        expires_at__isnull=False,
        expires_at__lte=now
    )

    for backup in expired_backups:

        try:
            if backup.backup_file:
                backup.backup_file.delete(save=False)

        except Exception:
            pass

        backup.delete()


# =========================================================
# BACKUP LIST
# =========================================================

def backup_list(request):

    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    # Remove expired backups whenever the page is opened.
    cleanup_expired_backups()

    backups = Backup.objects.order_by('-created_at')

    return render(
        request,
        'backup/backup.html',
        {
            'backups': backups
        }
    )


# =========================================================
# CREATE BACKUP
# =========================================================

def create_backup(request):

    if not is_admin(request.user):
        return JsonResponse(
            {
                'success': False,
                'error': 'You are not authorized to create backups.'
            },
            status=403
        )

    if request.method != 'POST':
        return JsonResponse(
            {
                'success': False,
                'error': 'Invalid request method.'
            },
            status=405
        )

    try:

        # -------------------------------------------------
        # CLEAN EXPIRED BACKUPS FIRST
        # -------------------------------------------------

        cleanup_expired_backups()


        # -------------------------------------------------
        # GET DATABASE SETTINGS
        # -------------------------------------------------

        database = settings.DATABASES['default']

        database_name = database['NAME']
        database_user = database['USER']
        database_password = database['PASSWORD']
        database_host = database['HOST']
        database_port = database['PORT']


        # -------------------------------------------------
        # GET RETENTION PERIOD
        # -------------------------------------------------

        try:
            retention_days = int(
                request.POST.get('retention_days', 30)
            )
        except (TypeError, ValueError):
            retention_days = 30


        # Only allow the options shown in the UI.
        allowed_retention = [1, 7, 30, 90]

        if retention_days not in allowed_retention:
            retention_days = 30


        # -------------------------------------------------
        # GET DESTINATION
        # -------------------------------------------------

        destination = request.POST.get(
            'destination',
            'system'
        )

        if destination not in ['system', 'download']:
            destination = 'system'


        # -------------------------------------------------
        # TIMESTAMP
        # -------------------------------------------------

        timestamp = timezone.localtime().strftime(
            '%Y-%m-%d_%H-%M-%S'
        )


        # -------------------------------------------------
        # TEMPORARY BACKUP FILES
        # -------------------------------------------------

        with tempfile.TemporaryDirectory() as temp_dir:

            dump_path = os.path.join(
                temp_dir,
                f'inventory_db_{timestamp}.dump'
            )

            zip_path = os.path.join(
                temp_dir,
                f'backup_{timestamp}.zip'
            )


            # -------------------------------------------------
            # POSTGRESQL DUMP
            # -------------------------------------------------

            environment = os.environ.copy()

            environment['PGPASSWORD'] = database_password


            command = [
                PG_DUMP_PATH,
                '--format=custom',
                '--file',
                dump_path,
                '--host',
                database_host,
                '--port',
                str(database_port),
                '--username',
                database_user,
                database_name,
            ]


            result = subprocess.run(
                command,
                env=environment,
                capture_output=True,
                text=True
            )


            if result.returncode != 0:

                return JsonResponse(
                    {
                        'success': False,
                        'error':
                            'PostgreSQL backup failed: '
                            + result.stderr
                    },
                    status=500
                )


            # -------------------------------------------------
            # CREATE ZIP
            # -------------------------------------------------

            with zipfile.ZipFile(
                zip_path,
                'w',
                compression=zipfile.ZIP_DEFLATED
            ) as zip_file:

                zip_file.write(
                    dump_path,
                    arcname=os.path.basename(dump_path)
                )


            # -------------------------------------------------
            # SAVE BACKUP RECORD
            # -------------------------------------------------

            with open(zip_path, 'rb') as backup_file:

                backup = Backup.objects.create(
                    expires_at=(
                        timezone.now()
                        + timedelta(days=retention_days)
                    )
                )


                backup.backup_file.save(
                    f'backup_{timestamp}.zip',
                    backup_file,
                    save=True
                )


        # -------------------------------------------------
        # RESPONSE
        # -------------------------------------------------

        download_url = (
            f'/backup/download/{backup.id}/'
        )


        return JsonResponse(
            {
                'success': True,
                'message':
                    'Backup created successfully.',
                'backup_id':
                    backup.id,
                'download_url':
                    download_url
            }
        )


    except Exception as error:

        return JsonResponse(
            {
                'success': False,
                'error': str(error)
            },
            status=500
        )


# =========================================================
# DOWNLOAD BACKUP
# =========================================================

def download_backup(request, backup_id):

    if not is_admin(request.user):
        return redirect('dashboard')


    try:

        backup = Backup.objects.get(
            id=backup_id
        )


        if not backup.backup_file:
            return JsonResponse(
                {
                    'success': False,
                    'error':
                        'Backup file not found.'
                },
                status=404
            )


        if not os.path.exists(
            backup.backup_file.path
        ):
            return JsonResponse(
                {
                    'success': False,
                    'error':
                        'Backup file no longer exists.'
                },
                status=404
            )


        return FileResponse(
            backup.backup_file.open('rb'),
            as_attachment=True,
            filename=os.path.basename(
                backup.backup_file.name
            )
        )


    except Backup.DoesNotExist:

        return JsonResponse(
            {
                'success': False,
                'error':
                    'Backup does not exist.'
            },
            status=404
        )


# =========================================================
# DELETE BACKUP
# =========================================================

def delete_backup(request, backup_id):

    if not is_admin(request.user):
        return JsonResponse(
            {
                'success': False,
                'error':
                    'You are not authorized to delete backups.'
            },
            status=403
        )


    if request.method != 'POST':
        return JsonResponse(
            {
                'success': False,
                'error':
                    'Invalid request method.'
            },
            status=405
        )


    try:

        backup = Backup.objects.get(
            id=backup_id
        )


        # Delete the actual ZIP file.
        if backup.backup_file:

            backup.backup_file.delete(
                save=False
            )


        # Delete database record.
        backup.delete()


        return JsonResponse(
            {
                'success': True,
                'message':
                    'Backup deleted successfully.'
            }
        )


    except Backup.DoesNotExist:

        return JsonResponse(
            {
                'success': False,
                'error':
                    'Backup does not exist.'
            },
            status=404
        )


    except Exception as error:

        return JsonResponse(
            {
                'success': False,
                'error': str(error)
            },
            status=500
        )