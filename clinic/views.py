from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from contactrequest.forms import ContactForm
from django.contrib import messages


def home(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your appointment request has been submitted successfully!')
            return redirect('home')
        else:
            messages.error(request, 'There was an error submitting your request. Please check the form.')
            return render(request, 'home.html', {'form': form})
    else:
        form = ContactForm()
    return render(request, 'home.html', {'form': form})
