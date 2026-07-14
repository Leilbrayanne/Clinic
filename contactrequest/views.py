from .models import ContactRequest
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from django.utils.decorators import method_decorator
from django.http import JsonResponse
import json
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.utils import timezone
import logging

# Logger for error handling
logger = logging.getLogger(__name__)

@login_required  # Only logged-in users can access this view
def doctor_requests(request):
    """View to display all contact requests for doctors."""
    contact_requests = ContactRequest.objects.all().order_by('-created_at')  # Get all requests, ordered by creation date
    context = {'contact_requests': contact_requests}
    return render(request, 'dashboard_doctor/requests.html', context)

def contact_list(request):
    """
    View to list all contact requests in JSON format.
    """
    if request.method == 'GET':
        # Serialize the data
        data = [{
            'id': req.id,
            'fullname': req.fullname,
            'email': req.email,
            'phone': req.phone,
            'service': req.service,
            'appointmentDate': req.appointmentDate.isoformat(),  # Format the date as ISO
            'message': req.message,
        } for req in ContactRequest.objects.all()]  # Fetch all requests from the database
        return render(request, 'dashboard_doctor/contact_list.html', {'data': data})
    else:
        return JsonResponse({'error': 'Invalid method'}, status=405)

def submit_contact_form(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)  # Parse JSON data from the body
            fullname = data.get('fullname')
            email = data.get('email')
            phone = data.get('phone')
            service = data.get('service')
            appointmentDate_str = data.get('appointmentDate')
            message = data.get('message', '')  # Default to an empty message if not provided

            # Validation for required fields
            if not all([fullname, email, phone, service, appointmentDate_str]):
                return JsonResponse({'status': 'error', 'message': 'All fields are required'}, status=400)

            # Validate email
            try:
                validate_email(email)
            except ValidationError:
                return JsonResponse({'status': 'error', 'message': 'Invalid email address'}, status=400)

            # Validate appointment date format
            try:
                appointmentDate = timezone.datetime.strptime(appointmentDate_str, '%Y-%m-%d').date()
            except ValueError:
                return JsonResponse({'status': 'error', 'message': 'Invalid date format. Use YYYY-MM-DD'}, status=400)

            # Validate phone number (check if digits and length >= 6)
            if not phone.isdigit() or len(phone) < 6:
                return JsonResponse({'status': 'error', 'message': 'Invalid phone number'}, status=400)

            # Save the contact request form
            contact_form = ContactRequest(
                fullname=fullname,
                email=email,
                phone=phone,
                service=service,
                appointmentDate=appointmentDate,
                message=message,
            )
            contact_form.save()

            return JsonResponse({'status': 'success', 'message': 'Form submitted successfully'})

        except Exception as e:
            logger.exception(f"An error occurred: {e}")
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    else:
        return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)

from django.views.decorators.http import require_http_methods
from django.http import HttpResponse
from django.shortcuts import get_object_or_404


@require_http_methods(["POST"])
def delete_contact_request(request, id):
    """
    Deletes a contact request with the given ID and returns a JSON response.
    """
    try:
        # Get the ContactRequest instance
        contact_request = ContactRequest.objects.get(id=id)

        # Delete the contact request
        contact_request.delete()

        # Success message
        messages.success(request, f"Contact request #{id} deleted successfully")

        # Return a JSON response indicating success
        return JsonResponse({'status': 'success', 'message': f'Contact request {id} deleted successfully'})

    except ContactRequest.DoesNotExist:
        # Error message if the request is not found
        messages.error(request, f"Contact request #{id} not found")
        return JsonResponse({'status': 'error', 'message': f'Contact request {id} not found'}, status=404)

    except Exception as e:
        # General error message
        messages.error(request, f"Error deleting contact request: {str(e)}")
        return JsonResponse({'status': 'error', 'message': f'Error deleting contact request: {str(e)}'}, status=500)