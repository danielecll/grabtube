from django import forms


class urlForm(forms.Form):
    
    fformat = forms.ChoiceField(  # Use ChoiceField instead of CharField for select options
        label="",
        choices=[
            ("mp4", "MP4"),
            ("m4a", "M4A"),
            ("weba", "WEBA")
        ],
        widget=forms.Select(attrs={'class': 'select-field'})  # Change class for better styling
    )
    
