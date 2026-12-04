import re
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from .models import Item, Claim


MAX_IMAGE_SIZE_MB = 5
MAX_IMAGE_SIZE_BYTES = MAX_IMAGE_SIZE_MB * 1024 * 1024


def validate_image_size(image):
    if image and image.size > MAX_IMAGE_SIZE_BYTES:
        raise forms.ValidationError(f"Image file size must be under {MAX_IMAGE_SIZE_MB} MB.")
    return image


def validate_not_future_date(item_date):
    if item_date and item_date > timezone.localdate():
        raise forms.ValidationError("Date cannot be in the future.")
    return item_date


def validate_phone_number(phone):
    if not phone:
        return phone
    digits = re.sub(r'\D', '', phone)
    if len(digits) < 7 or len(digits) > 15:
        raise forms.ValidationError("Enter a valid phone number (7 to 15 digits).")
    return phone.strip()


class UserRegisterForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=50, 
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=50, 
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'College / Personal Email'})
    )
    password = forms.CharField(
        label="Password",
        min_length=6,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Create a password (min 6 chars)'})
    )
    confirm_password = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm your password'})
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Choose a unique username'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_password(self):
        password = self.cleaned_data.get("password")
        if password:
            validate_password(password)
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")
        return cleaned_data


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username', 'autofocus': True})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )


class LostItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['title', 'category', 'description', 'location', 'item_date', 'image']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. OnePlus Nord 4, Dell Laptop Charger, Casio Calculator'
            }),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 4, 
                'placeholder': 'Describe color, model, scratches, stickers, accessories, or other identifying features...'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. Central Library 2nd Floor, Cafeteria Table #4'
            }),
            'item_date': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date'
            }),
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }
        labels = {
            'title': 'Item Name',
            'location': 'Where was it lost?',
            'item_date': 'Date Lost',
            'image': 'Photo of Item (Optional)',
        }

    def clean_item_date(self):
        return validate_not_future_date(self.cleaned_data.get('item_date'))

    def clean_image(self):
        return validate_image_size(self.cleaned_data.get('image'))


class FoundItemForm(forms.ModelForm):
    storage_location = forms.CharField(
        max_length=200,
        required=True,
        label='Where is it currently kept?',
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': 'e.g. Submitted to Main Security Cabin / Kept safely with me (Block A 301)'
        })
    )

    class Meta:
        model = Item
        fields = ['title', 'category', 'description', 'location', 'item_date', 'storage_location', 'image']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. OnePlus Nord 4, Black Boat Airdopes Case, Silver Wristwatch'
            }),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 4, 
                'placeholder': 'Provide general condition without giving away secret details (so the owner can verify)...'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. Block C Bench, Near Physics Lab 102, Cafeteria'
            }),
            'item_date': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date'
            }),
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }
        labels = {
            'title': 'Item Name',
            'location': 'Where was it found?',
            'item_date': 'Date Found',
            'image': 'Photo of Item (Optional)',
        }

    def clean_item_date(self):
        return validate_not_future_date(self.cleaned_data.get('item_date'))

    def clean_image(self):
        return validate_image_size(self.cleaned_data.get('image'))


class ClaimSubmissionForm(forms.ModelForm):
    """Used by an owner claiming a FOUND item"""
    class Meta:
        model = Claim
        fields = ['proof_description', 'proof_image', 'contact_phone', 'contact_email']
        widgets = {
            'proof_description': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 4, 
                'placeholder': 'Explain why this belongs to you: unique scratches, lock screen wallpaper, serial number, specific stickers, contents inside, etc.'
            }),
            'proof_image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'contact_phone': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. +91 9876543210'
            }),
            'contact_email': forms.EmailInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. student@campus.edu'
            }),
        }
        labels = {
            'proof_description': 'Proof of Ownership & Identifying Details',
            'proof_image': 'Supporting Photo / Bill / Box (Optional)',
            'contact_phone': 'Your Contact Phone',
            'contact_email': 'Your Contact Email',
        }

    def clean_contact_phone(self):
        return validate_phone_number(self.cleaned_data.get('contact_phone'))

    def clean_proof_image(self):
        return validate_image_size(self.cleaned_data.get('proof_image'))


class FoundNoticeForm(forms.ModelForm):
    """Used by a finder reporting that they found a LOST item"""
    storage_location = forms.CharField(
        max_length=200,
        required=True,
        label='Current Storage / Handover Location',
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': 'e.g. Handed to Central Library Security Desk / With me in Room 204'
        })
    )

    class Meta:
        model = Claim
        fields = ['proof_description', 'storage_location', 'proof_image', 'contact_phone', 'contact_email']
        widgets = {
            'proof_description': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 4, 
                'placeholder': 'Tell the owner where you found it, its condition, and any details (e.g., "Found your phone on table 4 in the Cafeteria. Screen is intact and it is turned on.")'
            }),
            'proof_image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'contact_phone': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. +91 9876543210'
            }),
            'contact_email': forms.EmailInput(attrs={
                'class': 'form-control', 
                'placeholder': 'e.g. student@campus.edu'
            }),
        }
        labels = {
            'proof_description': 'Found Location & Message to Owner',
            'proof_image': 'Photo of Found Item (Optional)',
            'contact_phone': 'Your Contact Phone',
            'contact_email': 'Your Contact Email',
        }

    def clean_contact_phone(self):
        return validate_phone_number(self.cleaned_data.get('contact_phone'))

    def clean_proof_image(self):
        return validate_image_size(self.cleaned_data.get('proof_image'))
