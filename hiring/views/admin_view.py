from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Max
from django.shortcuts import render, redirect, get_object_or_404
from hiring.models import Jobseeker, Employer, JobPosting, Application,Sector, Company, AdminActivityLog
from hiring.helpers import redirect_if_user_not_admin, get_company_counts, get_sector_counts, log_admin_action

@redirect_if_user_not_admin
def admin_dashboard(request):
    context = {
        'jobseekers': Jobseeker.objects.all(),
        'employers': Employer.objects.all(),
        'job_postings': JobPosting.objects.all(),
        'applications': Application.objects.all(),
        'sectors': Sector.objects.all(),
        'companies': Company.objects.all(),
        'jobseeker_sector_counts': get_sector_counts(Jobseeker),
        'job_posting_sector_counts': get_sector_counts(JobPosting),
        'employer_company_counts': get_company_counts(),
    }

    return render(request, "admin_dashboard.html", context)

@login_required
@redirect_if_user_not_admin
def delete(request, model, id):
    model_mapping = {
        'jobseeker': Jobseeker,
        'employer': Employer,
        'job_posting': JobPosting,
    }

    if model not in model_mapping:
        return redirect('admin_dashboard')

    object = get_object_or_404(model_mapping[model], id=id)

    log_admin_action(request.user, 'DELETE', object)
    
    if model != 'job_posting':
        # Delete user it inherits
        User.objects.get(id=object.user.id).delete()
    else:
        object.delete()

    messages.success(request, f'{model} successfully deleted')

    return redirect('admin_dashboard')

@login_required
@redirect_if_user_not_admin
def toggle_active(request, user_id, choice):
    user = get_object_or_404(User, id=user_id)
    if choice == 'activate':
        user.is_active = True
        message = "User made active"
    else:
        user.is_active = False
        message = "User made inactive"
    user.save()

    log_admin_action(request.user, choice.capitalize(), getattr(user, 'jobseeker', None) or getattr(user, 'employer', None))

    messages.success(request, message)
    return redirect('admin_dashboard')

@redirect_if_user_not_admin
def activity_log_view(request):
    logs = AdminActivityLog.objects.all().order_by('-timestamp')
    return render(request, 'activity_log.html', {'logs': logs})