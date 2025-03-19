from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q, Value as V, Count, Sum, Max
from django.db.models.functions import Concat
from django.http import FileResponse, HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic.detail import DetailView
from django.views.generic.list import ListView
from django.views.generic.edit import FormView, DeleteView
from django.utils.timezone import now

from hiring.forms import (
    EmployerSignUpForm, JobseekerSignUpForm, SearchJobseekerForm, JobseekerProfileForm, MessageForm,
    EmployerProfileForm, CreateJobForm, FilterJobPostingsForm, ApplicationForm, RatingForm, FilterRatingForm
)
from hiring.models import (
    Jobseeker, Employer, JobPosting, Application, Favourite,
    Sector, Availability, Location, Education,
    Notification, Company, Rating, Message, Conversation
)
from hiring.helpers import (
    _signup,
    redirect_if_user_logged_in, redirect_if_user_not_employer, redirect_if_user_not_jobseeker, redirect_if_user_not_admin, redirect_if_user_is_jobseeker,
    UserIsJobseekerMixin, UserIsNotJobseekerMixin, UserIsEmployerMixin, UserIsNotEmployerMixin, UserRoleMixin,
    recommend_employers, recommend_jobs, recommend_jobseekers
)

@login_required
def message_list(request):
    conversations = Conversation.objects.filter(participants=request.user)

    conversation_data = []
    for conversation in conversations:
        other_user = conversation.participants.exclude(id=request.user.id).first()
        if other_user:
            conversation_data.append({
                "conversation": conversation,
                "other_user": other_user
            })

    return render(request, 'message_list.html', {
        'conversations': conversation_data
        })

@login_required
def conversation_detail(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    conversation = Conversation.objects.filter(participants=request.user).filter(participants=other_user).first()
    
    if not conversation:
        return HttpResponseForbidden("You do not have permission to access this conversation.")
    
    messages = Message.objects.filter(conversation=conversation).order_by('timestamp')

    return render(request, 'conversation_detail.html', {
        'conversation': conversation, 
        'messages': messages,
        'other_user': other_user
        })

@login_required
def send_message(request, user_id):
    sender = request.user
    recipient = get_object_or_404(User, id=user_id)

    conversation = Conversation.objects.filter(participants=sender).filter(participants=recipient).first()

    if not conversation:
        conversation = Conversation.objects.create()
        conversation.participants.set([sender, recipient])  

    if request.method == "POST":
        content = request.POST.get("content")
        if content:
            Message.objects.create(conversation=conversation, 
                                   sender=sender, 
                                   receiver=recipient,
                                   content=content, 
                                   )
            return redirect("message_detail", user_id=recipient.id)

    return render(request, "send_message.html", {
        "recipient": recipient, 
        "conversation": conversation
        })

@login_required
def start_conversation(request):
    query = request.GET.get("query", "")
    users = User.objects.exclude(id=request.user.id)

    if query:
        users = users.filter(username__icontains=query)

    return render(request, "start_conversation.html", {"users": users})