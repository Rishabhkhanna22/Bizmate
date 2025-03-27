from django import forms
from hiring.models import InterviewSlot

class InterviewForm(forms.Form):
    slot_id = forms.ModelChoiceField(queryset=InterviewSlot.objects.filter(available=True), empty_label="Select a slot")
