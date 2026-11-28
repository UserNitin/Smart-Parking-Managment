"""HTML form definitions kept separate from view logic."""

from django import forms
from django.utils import timezone

from .models import ParkingSlot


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
