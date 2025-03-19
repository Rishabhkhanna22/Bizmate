from django.contrib.auth import login
from django.shortcuts import render, redirect


def _validate_form(request, form):
    if form.is_valid():
        user_type = form.save()
        login(request, user_type.user)
        return redirect('home')
    return None


def _signup(request, form_class, template_name):
    if request.method == 'POST':
        form = form_class(request.POST)
        print(f"Form class: {form_class.__name__}")
        print(f"Form fields: {form.fields}")
        print(f"POST data: {request.POST}")
        response =  _validate_form(request, form)
        if response: return response
    else: form = form_class()
    return render(request, template_name, {'form': form})
