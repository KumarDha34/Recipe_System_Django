from django import forms
from django.contrib.auth.forms import UserCreationForm,AuthenticationForm
from .models import CustomUser
from django.contrib.auth.forms import PasswordChangeForm


class UserSignupForm(UserCreationForm):
    role = forms.ChoiceField(choices=[('contributors', 'Contributor'), ('user', 'User')])
    class Meta:
        model=CustomUser
        fields=['username','email','password1','password2','role']

class LoginForm(AuthenticationForm):
    class Meta:
        model=CustomUser
        fields=['username','password']


class AdminProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'first_name', 'last_name', 'profile_picture']

class AdminPasswordChangeForm(PasswordChangeForm):
    pass