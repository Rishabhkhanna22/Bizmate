from django.contrib.auth import login
from django.shortcuts import render, redirect


def _validate_form(request, form):
    if form.is_valid():
        user_type = form.save()
        login(request, user_type.user)
        return redirect('dashboard')


def _signup(request, form_class, template_name):
    if request.method == 'POST':
        form = form_class(request.POST)
        response =  _validate_form(request, form)
        if response:
            return response
    form = form_class()
    return render(request, template_name, {'form': form})
