from django import forms
from django.db.models import Q
from hiring.models import Jobseeker

class SearchJobseekerForm(forms.Form):
    q = forms.CharField(
        label="Search by Name",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter jobseeker's name..."})
    )

    skills = forms.CharField(
        label="Skills",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "E.g., Python, Java, Django"})
    )

    experience = forms.CharField(
        label="Experience",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "E.g. NotApple"})
    )

    availability = forms.ChoiceField(
        label="Availability",
        choices=[
            ("", "Any"),
            ("full-time", "Full-time"),
            ("part-time", "Part-time"),
            ("freelance", "Freelance"),
        ],
        required=False,
        widget=forms.Select(attrs={"class": "form-control"})
    )

    location = forms.CharField(
        label="Location",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter city or country"})
    )

    sort_by = forms.ChoiceField(
        label="Sort By",
        choices=[
            ("name", "Name (A-Z)"),
            ("availability", "Availability"),
        ],
        required=False,
        widget=forms.Select(attrs={"class": "form-control"})
    )

    def filter_jobseekers(self):
        jobseekers = Jobseeker.objects.all()

        if not self.is_valid():
            return jobseekers  # Return unfiltered if form is invalid

        query = self.cleaned_data.get("q", "").strip()
        skills = self.cleaned_data.get("skills", "").strip()
        experience = self.cleaned_data.get("experience")
        availability = self.cleaned_data.get("availability")
        location = self.cleaned_data.get("location", "").strip()
        sort_by = self.cleaned_data.get("sort_by")

        if query:
            if " " in query:
                first_name, last_name = query.split(" ", 1)
                jobseekers = jobseekers.filter(user__first_name__iexact=first_name, user__last_name__iexact=last_name)
            else:
                jobseekers = jobseekers.filter(
                    Q(user__first_name__icontains=query) | 
                    Q(user__last_name__icontains=query) |
                    Q(user__username__icontains=query)
                )

        if skills:
            skill_list = [skill.strip().lower() for skill in skills.split(",")]
            for skill in skill_list:
                jobseekers = jobseekers.filter(skills__icontains=skill)

        if experience:
            experience_list = [exper.strip().lower() for exper in experience.split(",")]
            for experience in experience_list:
                jobseekers = jobseekers.filter(experience__icontains=experience)

        if availability:
            jobseekers = jobseekers.filter(availability=availability)

        if location:
            jobseekers = jobseekers.filter(location__icontains=location)

        if sort_by == "availability":
            jobseekers = jobseekers.order_by("-availability")  
        elif sort_by == "name":
            jobseekers = jobseekers.order_by("user__first_name", "user__last_name")

        return jobseekers
