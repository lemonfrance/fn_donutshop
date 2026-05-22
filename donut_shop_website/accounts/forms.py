from django.contrib.auth import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser
from django import forms
from donuts.models import Customer

CUSTOMERS = Customer.objects.all()

class CustomUserCreationForm(UserCreationForm):
    #default fields = username, password1 (password) and password2 (confirm password)
    class Meta(UserCreationForm.Meta):
        model = CustomUser 
        fields = ['username',
                  'password1',
                  'password2']
    def __init__(self, *args, **kwargs):
        super(CustomUserCreationForm, self).__init__(*args, **kwargs)
        self.fields['customer_id']= forms.ModelChoiceField(CUSTOMERS,required=False, widget=forms.HiddenInput())

LoginUserForm = AuthenticationForm()
