from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Max
from django.shortcuts import render, redirect, get_object_or_404
from hiring.models import Jobseeker, Employer, JobPosting, Application,Sector, Company
from hiring.helpers import redirect_if_user_not_admin

@redirect_if_user_not_admin
def admin_dashboard(request):
    jobseekers = Jobseeker.objects.all()
    employers = Employer.objects.all()
    job_postings = JobPosting.objects.all()
    applications = Application.objects.all()
    companies = Company.objects.all()

    sectors = Sector.objects.all()

    jobseeker_sector_counts = Jobseeker.objects.values('sector_id').annotate(count=Count('sector_id'))
    jobseeker_total_counts = jobseeker_sector_counts.aggregate(Max('count'))
    for count in jobseeker_sector_counts:
        if count['sector_id'] != None:
            count['sector_id'] = Sector.objects.get(pk=count['sector_id'])
            count['percentage'] = round((count['count'] / jobseeker_total_counts['count__max']) * 100)
    job_postings_sector_counts = JobPosting.objects.values('sector_id').annotate(count=Count('sector_id'))
    job_postings_total_counts = job_postings_sector_counts.aggregate(Max('count'))
    for count in job_postings_sector_counts:
        if count['sector_id'] != None:
            count['sector_id'] = Sector.objects.get(pk=count['sector_id'])
            count['percentage'] = round((count['count'] / job_postings_total_counts['count__max']) * 100)
        
    employer_company_counts = Employer.objects.values('company_name_id').annotate(count=Count('company_name_id'))
    employer_company_total_counts = employer_company_counts.aggregate(Max('count'))
    for count in employer_company_counts:
        if count['company_name_id'] != None:
            count['company_name_id'] = Company.objects.get(pk=count['company_name_id'])
            count['percentage'] = round((count['count'] / employer_company_total_counts['count__max']) * 100)
    

    
    context = {
        'jobseekers' : jobseekers, 
        'employers':employers, 
        'job_postings':job_postings, 
        'applications': applications,
        'jobseeker_sector_counts': jobseeker_sector_counts,
        'job_posting_sector_counts': job_postings_sector_counts,
        'employer_company_counts': employer_company_counts,
        'sectors' : sectors,
        'companies': companies,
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

    messages.success(request, message)
    return redirect('admin_dashboard')