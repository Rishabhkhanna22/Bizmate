from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Q, Value as V
from django.db.models.functions import Concat
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy

from django.views import View
from django.views.generic import TemplateView
from django.views.generic.list import ListView
from django.views.generic.edit import CreateView

from hiring.forms import AdminCreationForm
from hiring.helpers import get_company_counts, get_sector_counts, log_admin_action, UserIsAdminMixin, send_admin_email
from hiring.models import Jobseeker, Employer, JobPosting, Application, Company, AdminActivityLog, Rating

"""Admin dashbiard view displaying main statistics and visualizations"""
class AdminDashboard(UserIsAdminMixin, TemplateView):
    template_name = "admin_dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get total counts for each model
        for model in [Jobseeker, Employer, JobPosting, Application, Company]:
            context[f'{model.__name__}_total'] = model.objects.count()
        
        # Get counts for each sector and company
        context['jobseeker_sector_counts'] = get_sector_counts(Jobseeker)
        context['job_posting_sector_counts'] = get_sector_counts(JobPosting)
        context['employer_company_counts'] = get_company_counts()

        return context

"""View for deleting an instance of a model"""
class DeleteInstanceView(UserIsAdminMixin, View):
    # Mapping of model names to model classes
    model_mapping = {
        'jobseeker': Jobseeker,
        'employer': Employer,
        'job_posting': JobPosting,
        'admin': User,
        'rating': Rating,
        'company': Company,
    }

    # Mapping of model names to success urls
    success_url_mapping = {
        'jobseeker': reverse_lazy('search_jobseeker'),  
        'employer': reverse_lazy('employer_list'),      
        'job_posting': reverse_lazy('job_postings'),   
        'admin': reverse_lazy('admin_list'),      
        'rating': reverse_lazy('list_rating'),        
        'company': reverse_lazy('company_list'),      
    }

    def post(self, request, model, id):
        # Check if model is valid, redirect to dashboard if not
        if model not in self.model_mapping:
            return redirect('admin_dashboard')

        # Get object to delete
        object = get_object_or_404(self.model_mapping[model], id=id)

        # Log deletion activity 
        log_admin_action(request.user, 'DELETE', object)
        
        if model == 'employer' or model == 'jobseeker':
            # Delete user it inherits
            user = User.objects.get(id=object.user.id)
            send_admin_email(user, 'delete')
            user.delete()
        else:
            object.delete()

        messages.success(request, f'{model} successfully deleted')

        return redirect(self.success_url_mapping.get(model, 'admin_dashboard'))

    def get(self, request, *args, **kwargs):
        return redirect('admin_dashboard')

""" View to toggle a user's active/inactive status"""
class ToggleActiveView(UserIsAdminMixin, View):

    def post(self, request, user_id, choice):
        user = get_object_or_404(User, id=user_id)

        # Activate or deactivate user based on choice
        if choice == 'activate':
            user.is_active = True
            message = "User made active"
        else:
            user.is_active = False
            message = "User made inactive"
        user.save()

        send_admin_email(user, choice)

        # Log activity
        log_admin_action(request.user, choice.upper(), getattr(user, 'jobseeker', None) or getattr(user, 'employer', None))

        messages.success(request, message)

        # Redirect based on user type
        if getattr(user, 'jobseeker', None) != None:
            return redirect('search_jobseeker')
        else:
            return redirect('employer_list')
    
    def get(self, request, *args, **kwargs):
        return redirect('admin_dashboard')

"""View to display the activity log"""
class ActivityLogView(UserIsAdminMixin, ListView):
    model = AdminActivityLog
    paginate_by = 25
    template_name = "activity_log.html"
    ordering = ["-timestamp"]

"""View to display a list of admins"""
class AdminListView(UserIsAdminMixin, ListView):
    model = User
    paginate_by = 25
    template_name = 'admin_list.html'
    ordering = ["-date_joined"]
    queryset = User.objects.filter(is_staff=True)

    def get_queryset(self):
        queryset = super().get_queryset().filter(is_staff=True)

        if query := self.request.GET.get("query", "").strip():
            queryset = queryset.annotate(full_name=Concat('first_name', V(' '), 'last_name')).filter(
                Q(full_name__icontains=query) |
                Q(username__icontains=query)
            )
        return queryset

    def get_context_data(self):
        return {**super().get_context_data(), "form": True}

"""View to create a new admin user"""
class AdminCreateView(UserIsAdminMixin, CreateView):
    model = User
    form_class = AdminCreationForm
    template_name = 'admin_form.html'
    success_url = reverse_lazy('admin_list')

    def form_valid(self, form):
        # Set user as staff
        form.instance.is_staff = True
        return super().form_valid(form)
