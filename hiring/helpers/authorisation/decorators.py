from django.shortcuts import redirect

from hiring.models import Employer, Jobseeker


def redirect_if_user_logged_in(func):
    def decorator(request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('home')
        else:
            return func(request, *args, **kwargs)
    return decorator


def redirect_if_user_not_employer(func):
    def decorator(request, *args, **kwargs):
        if not Employer.objects.filter(user=request.user).exists():
            return redirect('home')
        else:
            return func(request, *args, **kwargs)
    return decorator


def redirect_if_user_not_jobseeker(func):
    def decorator(request, *args, **kwargs):
        if not Jobseeker.objects.filter(user=request.user).exists():
            return redirect('home')
        else:
            return func(request, *args, **kwargs)
    return decorator

def redirect_if_user_is_admin(func):
    def decorator(request, *args, **kwargs):
        if request.user.is_staff:
            return redirect('admin_dashboard')
        else:
            return func(request, *args, **kwargs)
    return decorator
    

def redirect_if_user_not_admin(func):
    def decorator(request, *args, **kwargs):
        if not request.user.is_staff:
            return redirect('home')
        else:
            return func(request, *args, **kwargs)
    return decorator


def redirect_if_user_is_jobseeker(func):
    def decorator(request, *args, **kwargs):
        if Jobseeker.objects.filter(user=request.user).exists():
            return redirect('home')
        else:
            return func(request, *args, **kwargs)
    return decorator
