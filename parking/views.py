"""
Views for Smart Parking Manager.

Separation of concerns: all business logic lives here / in models;
HTML lives only in templates.
"""

from collections import defaultdict

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .billing import calculate_parking_fee
from .decorators import role_required
from .forms import LoginForm, SignUpForm, VehicleEntryForm, VehicleExitForm
from .models import ParkingSession, ParkingSlot, UserProfile


def _slot_counts():
    """Return free / occupied counts for dashboards."""
    return {
        'free_count': ParkingSlot.objects.filter(status=ParkingSlot.STATUS_FREE).count(),
        'occupied_count': ParkingSlot.objects.filter(status=ParkingSlot.STATUS_OCCUPIED).count(),
        'free_cars': ParkingSlot.objects.filter(
            status=ParkingSlot.STATUS_FREE, slot_type=ParkingSlot.TYPE_CAR
        ).count(),
        'free_bikes': ParkingSlot.objects.filter(
            status=ParkingSlot.STATUS_FREE, slot_type=ParkingSlot.TYPE_BIKE
        ).count(),
        'occupied_cars': ParkingSlot.objects.filter(
            status=ParkingSlot.STATUS_OCCUPIED, slot_type=ParkingSlot.TYPE_CAR
        ).count(),
        'occupied_bikes': ParkingSlot.objects.filter(
            status=ParkingSlot.STATUS_OCCUPIED, slot_type=ParkingSlot.TYPE_BIKE
        ).count(),
    }


def _build_floor_maps():
    """
    Group slots by floor for the 2D map.
    Each floor has rows of slots sorted by map_col.
    """
    floors = []
    slots_by_floor = defaultdict(list)
    for slot in ParkingSlot.objects.all():
        slots_by_floor[slot.floor].append(slot)

    for floor_code, floor_label in ParkingSlot.FLOOR_CHOICES:
        floor_slots = slots_by_floor.get(floor_code, [])
        if not floor_slots:
            continue

        rows = defaultdict(list)
        for slot in floor_slots:
            rows[slot.map_row].append(slot)

        ordered_rows = []
        for row_index in sorted(rows.keys()):
            ordered_rows.append(sorted(rows[row_index], key=lambda s: s.map_col))

        free = sum(1 for s in floor_slots if s.is_free)
        occupied = len(floor_slots) - free
        floors.append({
            'code': floor_code,
            'label': floor_label,
            'rows': ordered_rows,
            'free': free,
            'occupied': occupied,
            'total': len(floor_slots),
        })
    return floors


def _process_vehicle_entry(request, form, redirect_name='parking_map'):
    """Shared entry logic for classic form and map-selected slot."""
    vehicle_number = form.cleaned_data['vehicle_number']
    vehicle_type = form.cleaned_data['vehicle_type']
    slot_id = form.cleaned_data.get('slot_id')

    already_parked = ParkingSession.objects.filter(
        vehicle_number=vehicle_number,
        is_active=True,
    ).exists()
    if already_parked:
        messages.error(
            request,
            f'Vehicle {vehicle_number} is already parked. Exit it before entering again.',
        )
        return None

    if slot_id:
        free_slot = ParkingSlot.objects.filter(
            pk=slot_id,
            status=ParkingSlot.STATUS_FREE,
        ).first()
        if free_slot is None:
            messages.error(request, 'That slot is no longer available.')
            return None
        if free_slot.slot_type != vehicle_type:
            messages.error(
                request,
                f'Slot {free_slot.slot_number} is for {free_slot.get_slot_type_display()} only.',
            )
            return None
    else:
        free_slot = (
            ParkingSlot.objects
            .filter(slot_type=vehicle_type, status=ParkingSlot.STATUS_FREE)
            .order_by('floor', 'slot_number')
            .first()
        )
        if free_slot is None:
            type_label = dict(ParkingSlot.TYPE_CHOICES).get(vehicle_type, vehicle_type)
            messages.error(request, f'No free {type_label} slots available. Entry refused.')
            return None

    with transaction.atomic():
        free_slot.mark_occupied(vehicle_number)
        ParkingSession.objects.create(
            vehicle_number=vehicle_number,
            vehicle_type=vehicle_type,
            slot=free_slot,
            entry_time=timezone.now(),
            is_active=True,
        )

    messages.success(
        request,
        f'Vehicle {vehicle_number} allotted to slot {free_slot.slot_number} '
        f'({free_slot.get_floor_display()}).',
    )
    return redirect(redirect_name)


def _process_vehicle_exit(request, form, redirect_name='parking_map'):
    """Shared exit + billing logic."""
    vehicle_number = form.cleaned_data['vehicle_number']
    exit_time = form.cleaned_data['exit_time']

    session = (
        ParkingSession.objects
        .select_related('slot')
        .filter(vehicle_number=vehicle_number, is_active=True)
        .first()
    )
    if session is None:
        messages.error(request, f'No active parking session found for {vehicle_number}.')
        return None

    if exit_time < session.entry_time:
        messages.error(request, 'Exit time cannot be earlier than entry time.')
        return None

    try:
        fee = calculate_parking_fee(session.entry_time, exit_time)
    except ValueError as exc:
        messages.error(request, str(exc))
        return None

    with transaction.atomic():
        session.exit_time = exit_time
        session.fee = fee
        session.is_active = False
        session.save(update_fields=['exit_time', 'fee', 'is_active'])
        session.slot.mark_free()

    messages.success(
        request,
        f'Vehicle {vehicle_number} exited from {session.slot.slot_number}. '
        f'Parking fee: Rs. {fee}.',
    )
    return redirect(redirect_name)


@require_http_methods(['GET', 'POST'])
def login_view(request):
    """Authenticate users; lock account after 3 failed attempts."""
    if request.user.is_authenticated:
        return redirect('home')

    form = LoginForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        username = form.cleaned_data['username'].strip()
        password = form.cleaned_data['password']

        try:
            existing_user = User.objects.select_related('profile').get(username=username)
            profile = getattr(existing_user, 'profile', None)
            if profile and profile.is_locked:
                messages.error(
                    request,
                    'Account locked after 3 failed login attempts. Contact the administrator.',
                )
                return render(request, 'parking/login.html', {'form': form})
        except User.DoesNotExist:
            existing_user = None
            profile = None

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if hasattr(user, 'profile'):
                user.profile.reset_login_attempts()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}!')
            return redirect('parking_map')

        if profile is not None:
            profile.register_failed_login()
            remaining = max(0, 3 - profile.failed_login_attempts)
            if profile.is_locked:
                messages.error(
                    request,
                    'Account locked after 3 failed login attempts. Contact the administrator.',
                )
            else:
                messages.error(
                    request,
                    f'Invalid username or password. {remaining} attempt(s) remaining.',
                )
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'parking/login.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def signup_view(request):
    """Create a new Attendant or Manager account, then sign in."""
    if request.user.is_authenticated:
        return redirect('parking_map')

    form = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']
        role = form.cleaned_data['role']

        with transaction.atomic():
            user = User.objects.create_user(username=username, password=password)
            UserProfile.objects.create(user=user, role=role)

        login(request, user)
        messages.success(request, f'Account created. Welcome, {username}!')
        return redirect('parking_map')

    return render(request, 'parking/signup.html', {'form': form})


@login_required
def logout_view(request):
    """Terminate the user session completely."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required
def home_view(request):
    """Route each role to its own dashboard."""
    profile = getattr(request.user, 'profile', None)
    if profile is None:
        messages.error(request, 'No role assigned to this account.')
        logout(request)
        return redirect('login')

    # All roles land on the interactive map after login
    return redirect('parking_map')


@login_required
@require_http_methods(['GET', 'POST'])
def parking_map(request):
    """
    Interactive 2D parking map with floor tabs.
    Attendants can click a free slot to enter a vehicle, or an occupied slot to exit.
    Managers see the map read-only.
    """
    profile = getattr(request.user, 'profile', None)
    can_operate = profile is not None and profile.role == UserProfile.ROLE_ATTENDANT

    entry_form = VehicleEntryForm()
    exit_form = VehicleExitForm()
    selected_slot = None
    panel_mode = None  # 'entry' | 'exit' | None

    if request.method == 'POST':
        if not can_operate:
            messages.error(request, 'Managers cannot perform entry or exit actions.')
            return redirect('parking_map')

        action = request.POST.get('action')
        if action == 'entry':
            entry_form = VehicleEntryForm(request.POST)
            if entry_form.is_valid():
                result = _process_vehicle_entry(request, entry_form)
                if result is not None:
                    return result
            panel_mode = 'entry'
            slot_id = request.POST.get('slot_id')
            if slot_id:
                selected_slot = ParkingSlot.objects.filter(pk=slot_id).first()
        elif action == 'exit':
            exit_form = VehicleExitForm(request.POST)
            if exit_form.is_valid():
                result = _process_vehicle_exit(request, exit_form)
                if result is not None:
                    return result
            panel_mode = 'exit'

    # Prefill panel from query string (slot click)
    slot_param = request.GET.get('slot')
    if slot_param and request.method == 'GET':
        selected_slot = ParkingSlot.objects.filter(pk=slot_param).first()
        if selected_slot is None:
            messages.error(request, 'That parking slot was not found.')
        elif selected_slot.is_free:
            panel_mode = 'entry'
            entry_form = VehicleEntryForm(initial={
                'slot_id': selected_slot.id,
                'vehicle_type': selected_slot.slot_type,
            })
        else:
            panel_mode = 'exit'
            exit_form = VehicleExitForm(initial={
                'vehicle_number': selected_slot.vehicle_number or '',
            })

    active_floor = request.GET.get('floor') or (
        selected_slot.floor if selected_slot else ParkingSlot.FLOOR_B1
    )

    context = {
        'floors': _build_floor_maps(),
        'counts': _slot_counts(),
        'can_operate': can_operate,
        'entry_form': entry_form,
        'exit_form': exit_form,
        'selected_slot': selected_slot,
        'panel_mode': panel_mode,
        'active_floor': active_floor,
    }
    return render(request, 'parking/parking_map.html', context)


@role_required(UserProfile.ROLE_ATTENDANT)
def attendant_dashboard(request):
    """Attendant home: counts plus link to the interactive map."""
    context = {
        'counts': _slot_counts(),
        'slots': ParkingSlot.objects.all(),
        'floors': _build_floor_maps(),
    }
    return render(request, 'parking/attendant_dashboard.html', context)


@role_required(UserProfile.ROLE_MANAGER)
def manager_dashboard(request):
    """Manager home: parked vehicles list (read-only) + map link."""
    active_sessions = (
        ParkingSession.objects
        .filter(is_active=True)
        .select_related('slot')
        .order_by('entry_time')
    )
    context = {
        'active_sessions': active_sessions,
        'slots': ParkingSlot.objects.all(),
        'counts': _slot_counts(),
        'floors': _build_floor_maps(),
    }
    return render(request, 'parking/manager_dashboard.html', context)


@role_required(UserProfile.ROLE_ATTENDANT)
@require_http_methods(['GET', 'POST'])
def vehicle_entry(request):
    """Classic entry form — auto-allots first free slot of the chosen type."""
    form = VehicleEntryForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        result = _process_vehicle_entry(request, form, redirect_name='parking_map')
        if result is not None:
            return result

    return render(request, 'parking/vehicle_entry.html', {'form': form})


@role_required(UserProfile.ROLE_ATTENDANT)
@require_http_methods(['GET', 'POST'])
def vehicle_exit(request):
    """Classic exit form with manual exit time for billing tests."""
    initial = {}
    if request.GET.get('vehicle'):
        initial['vehicle_number'] = request.GET['vehicle'].upper()
    form = VehicleExitForm(request.POST or None, initial=initial)

    if request.method == 'POST' and form.is_valid():
        result = _process_vehicle_exit(request, form, redirect_name='parking_map')
        if result is not None:
            return result

    return render(request, 'parking/vehicle_exit.html', {'form': form})


@login_required
def slot_list(request):
    """Table view of all parking slots and their current status."""
    slots = ParkingSlot.objects.all()
    return render(request, 'parking/slot_list.html', {'slots': slots})
