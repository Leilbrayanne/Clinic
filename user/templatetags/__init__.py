from django import template

register = template.Library()

@register.filter
def has_role(user, role):
    if not user or not user.is_authenticated:
        return False
    if hasattr(user, 'is_superuser') and user.is_superuser:
        return True
    if hasattr(user, 'is_staff') and user.is_staff:
        return True
    return hasattr(user, role) and getattr(user, role, None)
register.filter('has_role', has_role)

@register.filter
def user_role(user):
    if not user or not user.is_authenticated:
        return None
    if user.is_superuser or user.is_staff or hasattr(user, 'manager') and user.manager:
        return 'manager'
    if hasattr(user, 'doctor_profile') and user.doctor_profile:
        return 'doctor'
    if hasattr(user, 'nurse_profile') and user.nurse_profile:
        return 'nurse'
    if hasattr(user, 'cashier_profile') and user.cashier_profile:
        return 'cashier'
    if hasattr(user, 'patient') and user.patient:
        return 'patient'
    return None
