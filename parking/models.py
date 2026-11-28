"""
Database models for Smart Parking Manager.
Stores user roles, parking slots, and active/completed parking sessions.
"""

from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    """Extends Django User with role and login lockout tracking."""

    ROLE_ATTENDANT = 'ATTENDANT'
    ROLE_MANAGER = 'MANAGER'
    ROLE_CHOICES = [
        (ROLE_ATTENDANT, 'Attendant'),
        (ROLE_MANAGER, 'Mall Manager'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    failed_login_attempts = models.PositiveIntegerField(default=0)
    is_locked = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.user.username} ({self.get_role_display()})'

    def register_failed_login(self):
        """Increment failed attempts and lock account after the limit."""
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= settings.MAX_LOGIN_ATTEMPTS:
            self.is_locked = True
        self.save(update_fields=['failed_login_attempts', 'is_locked'])

    def reset_login_attempts(self):
        """Clear lockout counters after a successful login."""
        self.failed_login_attempts = 0
        self.is_locked = False
        self.save(update_fields=['failed_login_attempts', 'is_locked'])


class ParkingSlot(models.Model):
    """A single parking bay on a floor map: Car or Bike, Free or Occupied."""

    TYPE_CAR = 'CAR'
    TYPE_BIKE = 'BIKE'
    TYPE_CHOICES = [
        (TYPE_CAR, 'Car'),
        (TYPE_BIKE, 'Bike'),
    ]

    STATUS_FREE = 'FREE'
    STATUS_OCCUPIED = 'OCCUPIED'
    STATUS_CHOICES = [
        (STATUS_FREE, 'Free'),
        (STATUS_OCCUPIED, 'Occupied'),
    ]

    # Floor codes used by the 2D map tabs
    FLOOR_B1 = 'B1'
    FLOOR_B2 = 'B2'
    FLOOR_G = 'G'
    FLOOR_CHOICES = [
        (FLOOR_B1, 'Basement 1'),
        (FLOOR_B2, 'Basement 2'),
        (FLOOR_G, 'Ground Floor'),
    ]

    slot_number = models.CharField(max_length=20, unique=True)
    slot_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=STATUS_FREE,
    )
    # Populated only when the slot is occupied
    vehicle_number = models.CharField(max_length=20, blank=True, null=True)

    # 2D map placement
    floor = models.CharField(max_length=5, choices=FLOOR_CHOICES, default=FLOOR_G)
    map_row = models.PositiveSmallIntegerField(default=0)
    map_col = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['floor', 'map_row', 'map_col', 'slot_number']

    def __str__(self):
        return f'{self.slot_number} ({self.get_slot_type_display()}) - {self.get_status_display()}'

    @property
    def is_free(self):
        return self.status == self.STATUS_FREE

    def mark_occupied(self, vehicle_number):
        """Occupy this slot with the given vehicle."""
        self.status = self.STATUS_OCCUPIED
        self.vehicle_number = vehicle_number.upper().strip()
        self.save(update_fields=['status', 'vehicle_number'])

    def mark_free(self):
        """Release this slot."""
        self.status = self.STATUS_FREE
        self.vehicle_number = None
        self.save(update_fields=['status', 'vehicle_number'])


class ParkingSession(models.Model):
    """
    One parking visit: entry until exit.
    Active sessions have exit_time = None.
    """

    vehicle_number = models.CharField(max_length=20)
    vehicle_type = models.CharField(max_length=10, choices=ParkingSlot.TYPE_CHOICES)
    slot = models.ForeignKey(
        ParkingSlot,
        on_delete=models.PROTECT,
        related_name='sessions',
    )
    entry_time = models.DateTimeField()
    exit_time = models.DateTimeField(blank=True, null=True)
    fee = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-entry_time']

    def __str__(self):
        state = 'Active' if self.is_active else f'Exited (Rs.{self.fee})'
        return f'{self.vehicle_number} @ {self.slot.slot_number} [{state}]'
