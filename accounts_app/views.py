from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import Group, User
from django.shortcuts import redirect, render

from accounts_app.permissions import is_admin


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        return render(
            request,
            'login/login.html',
            {
                'error': 'Invalid username or password.'
            }
        )

    return render(request, 'login/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


def user_list_view(request):
    if not is_admin(request.user):
        messages.warning(
            request,
            'You are not authorized to access this page. '
            'This section is available to Administrators only.'
        )
        return redirect('dashboard')

    if request.method == 'POST':

        action = request.POST.get('action', 'create')

        # =====================================================
        # CREATE USER
        # =====================================================

        if action == 'create':

            username = request.POST.get('username', '').strip()
            first_name = request.POST.get('first_name', '').strip()
            last_name = request.POST.get('last_name', '').strip()
            role = request.POST.get('role', '').strip()
            password = request.POST.get('password', '')
            confirm_password = request.POST.get('confirm_password', '')

            if not username:
                return render(
                    request,
                    'users/user_list.html',
                    {
                        'users': User.objects.all(),
                        'error': 'Username is required.'
                    }
                )

            if not password:
                return render(
                    request,
                    'users/user_list.html',
                    {
                        'users': User.objects.all(),
                        'error': 'Password is required.'
                    }
                )

            if password != confirm_password:
                return render(
                    request,
                    'users/user_list.html',
                    {
                        'users': User.objects.all(),
                        'error': 'Passwords do not match.'
                    }
                )

            if User.objects.filter(username=username).exists():
                return render(
                    request,
                    'users/user_list.html',
                    {
                        'users': User.objects.all(),
                        'error': 'Username already exists.'
                    }
                )

            if role not in ['Admin', 'Cashier']:
                return render(
                    request,
                    'users/user_list.html',
                    {
                        'users': User.objects.all(),
                        'error': 'Invalid user role.'
                    }
                )

            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=first_name,
                last_name=last_name
            )

            group = Group.objects.get(name=role)
            user.groups.add(group)

            return redirect('user_list')


        # =====================================================
        # EDIT USER
        # =====================================================

        elif action == 'edit':

            user_id = request.POST.get('user_id')

            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return redirect('user_list')

            username = request.POST.get('username', '').strip()
            first_name = request.POST.get('first_name', '').strip()
            last_name = request.POST.get('last_name', '').strip()
            role = request.POST.get('role', '').strip()
            password = request.POST.get('password', '')
            confirm_password = request.POST.get('confirm_password', '')

            if not username:
                return render(
                    request,
                    'users/user_list.html',
                    {
                        'users': User.objects.all(),
                        'error': 'Username is required.'
                    }
                )

            if User.objects.filter(
                username=username
            ).exclude(id=user.id).exists():
                return render(
                    request,
                    'users/user_list.html',
                    {
                        'users': User.objects.all(),
                        'error': 'Username already exists.'
                    }
                )

            if role not in ['Admin', 'Cashier']:
                return render(
                    request,
                    'users/user_list.html',
                    {
                        'users': User.objects.all(),
                        'error': 'Invalid user role.'
                    }
                )

            if password or confirm_password:

                if password != confirm_password:
                    return render(
                        request,
                        'users/user_list.html',
                        {
                            'users': User.objects.all(),
                            'error': 'Passwords do not match.'
                        }
                    )

                user.set_password(password)

            user.username = username
            user.first_name = first_name
            user.last_name = last_name

            user.save()

            user.groups.clear()

            group = Group.objects.get(name=role)
            user.groups.add(group)

            return redirect('user_list')


        # =====================================================
        # DELETE USER
        # =====================================================

        elif action == 'delete':

            user_id = request.POST.get('user_id')

            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return redirect('user_list')

            # Prevent deleting the account currently logged in.
            if user == request.user:
                return redirect('user_list')

            user.delete()

            return redirect('user_list')


    users = User.objects.all()

    return render(
        request,
        'users/user_list.html',
        {'users': users}
    )