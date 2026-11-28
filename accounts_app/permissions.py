from django.contrib.auth.models import User


def is_admin(user):
    return (
        user.is_authenticated
        and user.groups.filter(name='Admin').exists()
    )


def is_cashier(user):
    return (
        user.is_authenticated
        and user.groups.filter(name='Cashier').exists()
    )