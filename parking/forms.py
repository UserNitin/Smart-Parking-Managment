"""HTML form definitions kept separate from view logic."""

from django import forms
from django.contrib.auth.models import User
from django.utils import timezone

from .models import ParkingSlot, UserProfile


class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'Username',
            'autocomplete': 'username',
            'class': 'form-control',
        }),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Password',
            'autocomplete': 'current-password',
            'class': 'form-control',
        }),
    )


class SignUpForm(forms.Form):
    """Public registration for Attendant or Mall Manager accounts."""

    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'Choose a username',
            'autocomplete': 'username',
            'class': 'form-control',
        }),
    )
    password = forms.CharField(
        min_length=6,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Password (min 6 characters)',
            'autocomplete': 'new-password',
            'class': 'form-control',
        }),
    )
    confirm_password = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Re-enter password',
            'autocomplete': 'new-password',
            'class': 'form-control',
        }),
    )
    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        label='Role',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get('password')
        confirm = cleaned.get('confirm_password')
        if password and confirm and password != confirm:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned


class VehicleEntryForm(forms.Form):
    """
    Entry form used from the map (specific slot) or classic auto-allot flow.
    When slot_id is provided, that bay is used instead of first-free allotment.
    """

    vehicle_number = forms.CharField(
        max_length=20,
        label='Vehicle Number',
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. KA01AB1234',
            'class': 'form-control',
            'style': 'text-transform: uppercase;',
        }),
    )
    vehicle_type = forms.ChoiceField(
        choices=ParkingSlot.TYPE_CHOICES,
        label='Vehicle Type',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    slot_id = forms.IntegerField(
        required=False,
        widget=forms.HiddenInput(),
    )

    def clean_vehicle_number(self):
        number = self.cleaned_data['vehicle_number'].upper().strip()
        if not number:
            raise forms.ValidationError('Vehicle number is required.')
        return number


class VehicleExitForm(forms.Form):
    vehicle_number = forms.CharField(
        max_length=20,
        label='Vehicle Number',
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. KA01AB1234',
            'class': 'form-control',
            'style': 'text-transform: uppercase;',
        }),
    )
    # Manual exit time so testers can simulate long stays
    exit_time = forms.DateTimeField(
        label='Exit Time',
        input_formats=[
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
        ],
        widget=forms.DateTimeInput(
            attrs={
                'type': 'datetime-local',
                'class': 'form-control',
            },
            format='%Y-%m-%dT%H:%M',
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.is_bound:
            now = timezone.localtime()
            self.fields['exit_time'].initial = now.strftime('%Y-%m-%dT%H:%M')

    def clean_vehicle_number(self):
        return self.cleaned_data['vehicle_number'].upper().strip()

    def clean_exit_time(self):
        exit_time = self.cleaned_data['exit_time']
        if timezone.is_naive(exit_time):
            exit_time = timezone.make_aware(exit_time, timezone.get_current_timezone())
        return exit_time
