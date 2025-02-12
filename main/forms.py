from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class urlForm(forms.Form):
    url = forms.CharField(
        label="",
        widget=forms.TextInput(attrs={
            'class': 'input-field',  # Change class for better styling
            'placeholder': 'Input a YouTube link to get started'
        })
    )
    
    fformat = forms.ChoiceField(  # Use ChoiceField instead of CharField for select options
        label="",
        choices=[
            ("mp4", "MP4"),
            ("m4a", "M4A"),
            ("weba", "WEBA")
        ],
        widget=forms.Select(attrs={'class': 'select-field'})  # Change class for better styling
    )
    
class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('email',)
