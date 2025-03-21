from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.utils import timezone
from datetime import datetime
from hiring.models import Interview, InterviewSlot, Jobseeker, Employer
from django.contrib.auth.decorators import login_required

@login_required
def available_slots(request, employer_id):
    employer = get_object_or_404(Employer, id=employer_id)
    slots = InterviewSlot.objects.filter(recruiter=employer, available=True)

    return render(request, 'available_slots.html', {'employer': employer, 'slots': slots})

@login_required
def schedule_interview(request, jobseeker_id, slot_id):
    jobseeker = get_object_or_404(Jobseeker, id=jobseeker_id)
    employer = get_object_or_404(Employer, id=request.POST.get('employer_id'))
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

@login_required
def interview_confirmation(request, interview_id):
    interview = get_object_or_404(Interview, id=interview_id)
    return render(request, 'interview_confirmation.html', {'interview': interview})
