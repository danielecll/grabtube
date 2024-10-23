from django import forms

class urlForm(forms.Form):
    url = forms.CharField(label="", widget=forms.TextInput(attrs={'class':'url', 'placeholder': 'Input a YouTube link to get started'}))      
    
    _format = forms.CharField(label="", widget=forms.Select(choices=[("mp4", "mp4"), ("m4a", "m4a"), ("weba", "weba")]))

    
    
