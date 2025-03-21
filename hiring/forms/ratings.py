from django import forms
from hiring.models import Rating

class RatingForm(forms.ModelForm):

    class Meta:
        model = Rating
        fields = ['value']