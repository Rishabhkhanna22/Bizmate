from django import forms
from hiring.models import Rating

class RatingForm(forms.ModelForm):
    """Form for rating a candidate"""

    class Meta:
        model = Rating
        fields = ['value']