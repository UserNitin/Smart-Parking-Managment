"""Django admin registration for parking models."""

from django.contrib import admin

from .models import ParkingSession, ParkingSlot, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'failed_login_attempts', 'is_locked')
    list_filter = ('role', 'is_locked')
    search_fields = ('user__username',)


@admin.register(ParkingSlot)
class ParkingSlotAdmin(admin.ModelAdmin):
    list_display = (
        'slot_number', 'floor', 'slot_type', 'status',
        'vehicle_number', 'map_row', 'map_col',
    )
    list_filter = ('floor', 'slot_type', 'status')
    search_fields = ('slot_number', 'vehicle_number')


@admin.register(ParkingSession)
class ParkingSessionAdmin(admin.ModelAdmin):
    list_display = (
        'vehicle_number',
        'vehicle_type',
        'slot',
        'entry_time',
        'exit_time',
        'fee',
        'is_active',
    )
    list_filter = ('vehicle_type', 'is_active')
    search_fields = ('vehicle_number',)
