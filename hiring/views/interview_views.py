from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, Http404
from django.utils import timezone
from datetime import datetime
from hiring.models import Interview, InterviewSlot, Jobseeker, Employer, Application
from django.contrib.auth.decorators import login_required

"""View to list all available interview slots for a specific employer"""
@login_required
def available_slots(request, employer_id):
    employer = get_object_or_404(Employer, id=employer_id)
    slots = InterviewSlot.objects.filter(recruiter=employer, available=True)
    return render(request, 'available_slots.html', {'employer': employer, 'slots': slots})

"""View to schedule an interview based on selected application and slot"""
@login_required
def schedule(request, application_id):
    # Validate required parameters first
    employer_id = request.POST.get('employer_id')
    slot_id = request.POST.get('slot_id')

    if not employer_id or not slot_id:
        return HttpResponse("Error: Missing required parameters", status=400)

    # Get application or 404
    application = get_object_or_404(Application, id=application_id)
    jobseeker = application.jobseeker

    # Get employer or let it raise 404
    try:
        employer = Employer.objects.get(id=employer_id)
    except Employer.DoesNotExist:
        raise Http404("Employer not found")

    # Get slot or 404
    slot = get_object_or_404(InterviewSlot, id=slot_id)

    if not slot.available:
        return HttpResponse("Error: Slot is not available", status=400)

    interview_time = timezone.make_aware(
        datetime.combine(slot.date, slot.time),
        timezone.get_current_timezone()
    )

    interview = Interview.objects.create(
        jobseeker=jobseeker,
        employer=employer,
        slot=slot,
        scheduled_time=interview_time,
        status="Scheduled"
    )

    slot.available = False
    slot.save()

    return redirect('interview_confirmation', interview_id=interview.id)

"""View to confirm an interview"""
@login_required
def interview_confirmation(request, interview_id):
    interview = get_object_or_404(Interview, id=interview_id)
    return render(request, 'interview_confirmation.html', {'interview': interview})
