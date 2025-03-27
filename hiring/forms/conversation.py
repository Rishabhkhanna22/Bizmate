from django import forms
from hiring.models import Message

class MessageForm(forms.ModelForm):
    """Form for creating a new message in a conversation."""
    
    class Meta:
        model = Message
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(attrs={
                "rows": 3,
                "class": "form-control",
                "placeholder": "Type your message here..."
            })
        }
