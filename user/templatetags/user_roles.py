from django import template

register = template.Library()

@register.simple_tag
def user_role(user):
    if not user or not user.is_authenticated:
        return ''
    try:
        if user.is_superuser or user.is_staff or (hasattr(user, 'manager') and user.manager):
            return 'manager'
        if hasattr(user, 'doctor_profile') and user.doctor_profile:
            return 'doctor'
        if hasattr(user, 'nurse_profile') and user.nurse_profile:
            return 'nurse'
        if hasattr(user, 'cashier_profile') and user.cashier_profile:
            return 'cashier'
        if hasattr(user, 'patient') and user.patient:
            return 'patient'
    except Exception:
        pass
    return ''

@register.filter
def has_role(user, role):
    return user_role(user) == role
