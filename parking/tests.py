"""Unit tests for billing, map entry, and core parking rules."""

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.utils import timezone

from .billing import calculate_parking_fee
from .models import ParkingSlot, UserProfile


class BillingTests(TestCase):
    def test_first_hour_fee(self):
        start = timezone.now()
        end = start + timedelta(minutes=30)
        self.assertEqual(calculate_parking_fee(start, end), Decimal('20'))

    def test_exact_one_hour(self):
        start = timezone.now()
        end = start + timedelta(hours=1)
        self.assertEqual(calculate_parking_fee(start, end), Decimal('20'))

    def test_additional_hours(self):
        start = timezone.now()
        end = start + timedelta(hours=2, minutes=1)
        self.assertEqual(calculate_parking_fee(start, end), Decimal('40'))

    def test_fee_cap(self):
        start = timezone.now()
        end = start + timedelta(hours=20)
        self.assertEqual(calculate_parking_fee(start, end), Decimal('100'))


class EntryExitTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='attendant', password='attend123')
        UserProfile.objects.create(user=self.user, role=UserProfile.ROLE_ATTENDANT)
        self.slot = ParkingSlot.objects.create(
            slot_number='B1-C01',
            slot_type=ParkingSlot.TYPE_CAR,
            floor=ParkingSlot.FLOOR_B1,
            map_row=0,
            map_col=0,
        )

    def test_vehicle_entry_allots_first_free_slot(self):
        self.client.login(username='attendant', password='attend123')
        response = self.client.post('/entry/', {
            'vehicle_number': 'KA01AB1234',
            'vehicle_type': 'CAR',
        })
        self.assertEqual(response.status_code, 302)
        self.slot.refresh_from_db()
        self.assertEqual(self.slot.status, ParkingSlot.STATUS_OCCUPIED)
        self.assertEqual(self.slot.vehicle_number, 'KA01AB1234')

    def test_map_entry_uses_clicked_slot(self):
        self.client.login(username='attendant', password='attend123')
        response = self.client.post('/map/', {
            'action': 'entry',
            'vehicle_number': 'KA09ZZ9999',
            'vehicle_type': 'CAR',
            'slot_id': self.slot.id,
        })
        self.assertEqual(response.status_code, 302)
        self.slot.refresh_from_db()
        self.assertEqual(self.slot.vehicle_number, 'KA09ZZ9999')

    def test_duplicate_entry_rejected(self):
        self.client.login(username='attendant', password='attend123')
        self.client.post('/entry/', {
            'vehicle_number': 'KA01AB1234',
            'vehicle_type': 'CAR',
        })
        response = self.client.post('/entry/', {
            'vehicle_number': 'KA01AB1234',
            'vehicle_type': 'CAR',
        })
        self.assertContains(response, 'already parked')

    def test_manager_cannot_access_entry(self):
        manager = User.objects.create_user(username='manager', password='manage123')
        UserProfile.objects.create(user=manager, role=UserProfile.ROLE_MANAGER)
        self.client.login(username='manager', password='manage123')
        response = self.client.get('/entry/')
        self.assertEqual(response.status_code, 302)

    def test_map_page_loads(self):
        self.client.login(username='attendant', password='attend123')
        response = self.client.get('/map/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Parking Map')


class SignUpTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_signup_creates_profile_and_logs_in(self):
        response = self.client.post('/signup/', {
            'username': 'newuser',
            'password': 'secret12',
            'confirm_password': 'secret12',
            'role': UserProfile.ROLE_ATTENDANT,
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())
        user = User.objects.get(username='newuser')
        self.assertEqual(user.profile.role, UserProfile.ROLE_ATTENDANT)


class LoginLockoutTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='attendant', password='attend123')
        self.profile = UserProfile.objects.create(
            user=self.user,
            role=UserProfile.ROLE_ATTENDANT,
        )

    def test_lockout_after_three_failures(self):
        for _ in range(3):
            self.client.post('/login/', {
                'username': 'attendant',
                'password': 'wrong',
            })
        self.profile.refresh_from_db()
        self.assertTrue(self.profile.is_locked)

        response = self.client.post('/login/', {
            'username': 'attendant',
            'password': 'attend123',
        })
        self.assertContains(response, 'Account locked')
