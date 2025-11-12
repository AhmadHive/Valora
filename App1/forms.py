from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import payres, stores, Customer

# Platform Forms
class PlatformSignUpForm(UserCreationForm):
    class Meta:
        model = payres
        fields = ['Name', 'email', 'username']

class PlatformLoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

# Store Forms
class StoreSignupForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = Customer
        fields = ["name", "email", "phone", "password"]

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm = cleaned_data.get("confirm_password")

        if password and confirm and password != confirm:
            self.add_error("confirm_password", "Passwords do not match")

        return cleaned_data

class StoreLoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

# Store Creation Form
class CreateStoreForm(forms.ModelForm):
    class Meta:
        model = stores
        fields = [
            'Store_Name', 'slug', 'field', 'logo', 'phone', 'Market_Email',
            'Used_currency', 'theme_color', 'text_color',
            'button_color', 'header_color', 'footer_color', 'background_color',
            'font_family', 'logo_size',
        ]
        
        widgets = {
            'Store_Name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter store name'}),
            'slug': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Unique slug'}),
            # ... rest of the widgets
        }