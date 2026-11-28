"""
Seed demo users and multi-floor parking slots for the 2D map.

Usage:
    python manage.py setup_parking
"""

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from parking.models import ParkingSlot, UserProfile


# Each floor: list of (slot_number, slot_type, row, col)
# Two facing rows with a drive aisle rendered between row 0 and row 1 in the UI.
FLOOR_LAYOUTS = {
    ParkingSlot.FLOOR_B1: [
        # Top row — cars
        ('B1-C01', ParkingSlot.TYPE_CAR, 0, 0),
        ('B1-C02', ParkingSlot.TYPE_CAR, 0, 1),
        ('B1-C03', ParkingSlot.TYPE_CAR, 0, 2),
        ('B1-C04', ParkingSlot.TYPE_CAR, 0, 3),
        ('B1-C05', ParkingSlot.TYPE_CAR, 0, 4),
        # Bottom row — cars
        ('B1-C06', ParkingSlot.TYPE_CAR, 1, 0),
        ('B1-C07', ParkingSlot.TYPE_CAR, 1, 1),
        ('B1-C08', ParkingSlot.TYPE_CAR, 1, 2),
        ('B1-C09', ParkingSlot.TYPE_CAR, 1, 3),
        ('B1-C10', ParkingSlot.TYPE_CAR, 1, 4),
    ],
    ParkingSlot.FLOOR_B2: [
        ('B2-C01', ParkingSlot.TYPE_CAR, 0, 0),
        ('B2-C02', ParkingSlot.TYPE_CAR, 0, 1),
        ('B2-C03', ParkingSlot.TYPE_CAR, 0, 2),
        ('B2-C04', ParkingSlot.TYPE_CAR, 0, 3),
        ('B2-B01', ParkingSlot.TYPE_BIKE, 0, 4),
        ('B2-B02', ParkingSlot.TYPE_BIKE, 0, 5),
        ('B2-C05', ParkingSlot.TYPE_CAR, 1, 0),
        ('B2-C06', ParkingSlot.TYPE_CAR, 1, 1),
        ('B2-C07', ParkingSlot.TYPE_CAR, 1, 2),
        ('B2-C08', ParkingSlot.TYPE_CAR, 1, 3),
        ('B2-B03', ParkingSlot.TYPE_BIKE, 1, 4),
        ('B2-B04', ParkingSlot.TYPE_BIKE, 1, 5),
    ],
    ParkingSlot.FLOOR_G: [
        ('G-C01', ParkingSlot.TYPE_CAR, 0, 0),
        ('G-C02', ParkingSlot.TYPE_CAR, 0, 1),
        ('G-C03', ParkingSlot.TYPE_CAR, 0, 2),
        ('G-C04', ParkingSlot.TYPE_CAR, 0, 3),
        ('G-B01', ParkingSlot.TYPE_BIKE, 0, 4),
        ('G-B02', ParkingSlot.TYPE_BIKE, 0, 5),
        ('G-C05', ParkingSlot.TYPE_CAR, 1, 0),
        ('G-C06', ParkingSlot.TYPE_CAR, 1, 1),
        ('G-C07', ParkingSlot.TYPE_CAR, 1, 2),
        ('G-C08', ParkingSlot.TYPE_CAR, 1, 3),
        ('G-B03', ParkingSlot.TYPE_BIKE, 1, 4),
        ('G-B04', ParkingSlot.TYPE_BIKE, 1, 5),
    ],
}


class Command(BaseCommand):
    help = 'Create demo accounts and multi-floor parking map slots.'

    def handle(self, *args, **options):
        self._create_user(
            username='attendant',
            password='attend123',
            role=UserProfile.ROLE_ATTENDANT,
        )
        self._create_user(
            username='manager',
            password='manage123',
            role=UserProfile.ROLE_MANAGER,
        )

        # Rebuild slot map so floor/row/col always match the designed layout.
        # Active sessions would block deletes — clear only when safe, else update.
        if ParkingSlot.objects.filter(status=ParkingSlot.STATUS_OCCUPIED).exists():
            self.stdout.write(self.style.WARNING(
                'Some slots are occupied — updating layout fields in place (not deleting).'
            ))
            created_or_updated = self._upsert_slots()
        else:
            ParkingSlot.objects.all().delete()
            created_or_updated = self._upsert_slots()

        self.stdout.write(self.style.SUCCESS(
            f'Setup complete. Slots created/updated: {created_or_updated}.'
        ))
        self.stdout.write('Attendant login: attendant / attend123')
        self.stdout.write('Manager login:   manager / manage123')

    def _upsert_slots(self):
        count = 0
        for floor, slots in FLOOR_LAYOUTS.items():
            for slot_number, slot_type, row, col in slots:
                defaults = {
                    'slot_type': slot_type,
                    'floor': floor,
                    'map_row': row,
                    'map_col': col,
                }
                slot, created = ParkingSlot.objects.get_or_create(
                    slot_number=slot_number,
                    defaults={
                        **defaults,
                        'status': ParkingSlot.STATUS_FREE,
                        'vehicle_number': None,
                    },
                )
                if not created:
                    for field, value in defaults.items():
                        setattr(slot, field, value)
                    slot.save(update_fields=list(defaults.keys()))
                count += 1
                action = 'Created' if created else 'Updated'
                self.stdout.write(f'  {action} {slot_number} on floor {floor}')
        return count

    def _create_user(self, username, password, role):
        user, created = User.objects.get_or_create(username=username)
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(f'Created user: {username}')
        else:
            user.set_password(password)
            user.save()
            self.stdout.write(f'Updated password for existing user: {username}')

        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.role = role
        profile.failed_login_attempts = 0
        profile.is_locked = False
        profile.save()
