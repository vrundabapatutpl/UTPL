from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User

_input_class = 'appearance-none block w-full px-3 py-2 border border-border bg-surface text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary sm:text-sm'

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('email', 'full_name', 'role')
        widgets = {
            'email': forms.EmailInput(attrs={'class': _input_class}),
            'full_name': forms.TextInput(attrs={'class': _input_class}),
            'role': forms.Select(attrs={'class': _input_class}),
        }

class CustomUserChangeForm(UserChangeForm):
    password = None # We won't let admin change passwords directly here for simplicity
    class Meta:
        model = User
        fields = ('email', 'full_name', 'role', 'is_active')
        widgets = {
            'email': forms.EmailInput(attrs={'class': _input_class}),
            'full_name': forms.TextInput(attrs={'class': _input_class}),
            'role': forms.Select(attrs={'class': _input_class}),
        }
