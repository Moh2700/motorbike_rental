
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory, TestCase
from django.utils import timezone

from motorbike_rental.models import bikeuser, tblmotorbike, Booking
from motorbike_rental.views import hire_motorbike


class BookingModelTests(TestCase):

    def setUp(self):
        self.user = bikeuser.objects.create(
            first_name='John',
            last_name='Smith',
            email='john@example.com',
            username='newrider',
            password='test-password',
            phone_number='07123456789',
            date_of_birth=date(1995, 5, 10),
            driving_licence_number='SMITH123456AB9CD',
            role='customer'
        )

        self.bike = tblmotorbike.objects.create(
            bike_make='Honda',
            bike_model='CB500',
            bike_year='2024',
            bike_price='50',
            bike_imgsrc='honda.jpg',
            bike_plate_number='AB24CDE',
            bike_status='available',
            bike_daily_rate=Decimal('50.00')
        )

    def create_booking(self, **overrides):
        data = {
            'rentaluser': self.user,
            'motorbike': self.bike,
            'pickup_date': date(2027, 1, 10),
            'return_date': date(2027, 1, 12),
            'total_days': 3,
            'total_price': Decimal('150.00'),
        }

        data.update(overrides)

        return Booking.objects.create(**data)

    def test_create_booking_successfully(self):
        """A booking should be saved successfully."""

        booking = self.create_booking()

        self.assertEqual(Booking.objects.count(), 1)
        self.assertEqual(booking.rentaluser, self.user)
        self.assertEqual(booking.motorbike, self.bike)

    def test_booking_default_statuses(self):
        """A new booking should have the correct default statuses."""

        booking = self.create_booking()

        self.assertEqual(booking.booking_status, 'pending')
        self.assertEqual(booking.hiring_status, 'request')

    def test_booking_reference_is_generated(self):
        """A booking should receive a reference."""

        booking = self.create_booking()

        self.assertIsNotNone(booking.booking_reference)
        self.assertTrue(booking.booking_reference)

    def test_booking_reference_is_unique(self):
        """Each booking should have a different reference."""

        booking1 = self.create_booking()

        booking2 = self.create_booking(
            pickup_date=date(2027, 1, 15),
            return_date=date(2027, 1, 17)
        )

        self.assertNotEqual(
            booking1.booking_reference,
            booking2.booking_reference
        )

    def test_booking_dates_are_saved(self):
        """Pickup and return dates should be stored correctly."""

        booking = self.create_booking()

        self.assertEqual(
            booking.pickup_date,
            date(2027, 1, 10)
        )

        self.assertEqual(
            booking.return_date,
            date(2027, 1, 12)
        )

    def test_booking_price_is_saved(self):
        """The total booking price should be stored correctly."""

        booking = self.create_booking()

        self.assertEqual(
            booking.total_price,
            Decimal('150.00')
        )

    def test_booking_total_days_is_saved(self):
        """The total rental days should be stored correctly."""

        booking = self.create_booking()

        self.assertEqual(booking.total_days, 3)

    def test_booking_verification_defaults(self):
        """Verification fields should default to False."""

        booking = self.create_booking()

        self.assertFalse(booking.licence_verified)
        self.assertFalse(booking.age_verified)
        self.assertFalse(booking.identity_verified)
        self.assertFalse(booking.payment_verified)


class BookingViewTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

        self.user = bikeuser.objects.create(
            first_name='John',
            last_name='Smith',
            email='john@example.com',
            username='newrider',
            password='test-password',
            phone_number='07123456789',
            date_of_birth=date(1995, 5, 10),
            driving_licence_number='SMITH123456AB9CD',
            role='customer'
        )

        self.bike = tblmotorbike.objects.create(
            bike_make='Honda',
            bike_model='CB500',
            bike_year='2024',
            bike_price='50',
            bike_imgsrc='honda.jpg',
            bike_plate_number='AB24CDE',
            bike_status='available',
            bike_daily_rate=Decimal('50.00')
        )

        self.pickup = (
            timezone.localdate() + timedelta(days=10)
        )

        self.return_date = self.pickup + timedelta(days=3)

    def create_request(self, data, logged_in=True):

        request = self.factory.post(
            f'/motorbike_rental/hire_motorbike/{self.bike.id}/',
            data
        )

        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)
        request.session.save()

        if logged_in:
            request.session['bikeuser_id'] = self.user.id

        request.user = AnonymousUser()
        request._messages = FallbackStorage(request)

        return request

    def create_existing_booking(
        self,
        pickup_date,
        return_date,
        status='pending'
    ):

        return Booking.objects.create(
            rentaluser=self.user,
            motorbike=self.bike,
            pickup_date=pickup_date,
            return_date=return_date,
            total_days=(return_date - pickup_date).days,
            total_price=Decimal('150.00'),
            booking_status=status
        )

    def booking_data(self, pickup=None, return_date=None):

        return {
            'pickup_date': (
                pickup or self.pickup
            ).strftime('%Y-%m-%d'),

            'return_date': (
                return_date or self.return_date
            ).strftime('%Y-%m-%d')
        }

    def test_successful_motorbike_booking(self):
        """A logged-in customer should book an available bike."""

        request = self.create_request(self.booking_data())

        response = hire_motorbike(request, self.bike.id)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.url,
            '/motorbike_rental/go_dashboard'
        )

        booking = Booking.objects.get()

        self.assertEqual(booking.rentaluser, self.user)
        self.assertEqual(booking.motorbike, self.bike)
        self.assertEqual(booking.total_days, 3)
        self.assertEqual(
            booking.total_price,
            Decimal('150.00')
        )
        self.assertEqual(booking.booking_status, 'pending')
        self.assertEqual(booking.hiring_status, 'request')

    def test_reject_pickup_date_in_the_past(self):
        """A pickup date in the past should be rejected."""

        past_date = timezone.localdate() - timedelta(days=1)

        request = self.create_request(
            self.booking_data(
                pickup=past_date,
                return_date=past_date + timedelta(days=3)
            )
        )

        response = hire_motorbike(request, self.bike.id)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Booking.objects.count(), 0)

    def test_reject_return_date_before_pickup(self):
        """A return date before pickup should be rejected."""

        request = self.create_request(
            self.booking_data(
                pickup=self.pickup,
                return_date=self.pickup - timedelta(days=1)
            )
        )

        response = hire_motorbike(request, self.bike.id)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Booking.objects.count(), 0)

    def test_reject_return_date_equal_to_pickup(self):
        """Pickup and return dates cannot be the same."""

        request = self.create_request(
            self.booking_data(
                pickup=self.pickup,
                return_date=self.pickup
            )
        )

        response = hire_motorbike(request, self.bike.id)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Booking.objects.count(), 0)

    def test_reject_overlapping_booking(self):
        """The same bike cannot be booked for overlapping dates."""

        self.create_existing_booking(
            self.pickup,
            self.return_date
        )

        request = self.create_request(
            self.booking_data(
                pickup=self.pickup + timedelta(days=1),
                return_date=self.return_date + timedelta(days=2)
            )
        )

        response = hire_motorbike(request, self.bike.id)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Booking.objects.count(), 1)

    def test_allow_booking_after_existing_booking(self):
        """A booking can start when the previous rental ends."""

        self.create_existing_booking(
            self.pickup,
            self.return_date
        )

        new_pickup = self.return_date
        new_return = new_pickup + timedelta(days=2)

        request = self.create_request(
            self.booking_data(
                pickup=new_pickup,
                return_date=new_return
            )
        )

        response = hire_motorbike(request, self.bike.id)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Booking.objects.count(), 2)

    def test_login_required_before_booking(self):
        """A visitor without a session cannot create a booking."""

        request = self.create_request(
            self.booking_data(),
            logged_in=False
        )

        response = hire_motorbike(request, self.bike.id)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.url,
            '/motorbike_rental/go_dashboard'
        )
        self.assertEqual(Booking.objects.count(), 0)

    def test_reject_missing_pickup_date(self):
        """A booking must have a pickup date."""

        data = self.booking_data()
        data['pickup_date'] = ''

        request = self.create_request(data)

        response = hire_motorbike(request, self.bike.id)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Booking.objects.count(), 0)

    def test_reject_missing_return_date(self):
        """A booking must have a return date."""

        data = self.booking_data()
        data['return_date'] = ''

        request = self.create_request(data)

        response = hire_motorbike(request, self.bike.id)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Booking.objects.count(), 0)

    def test_reject_invalid_pickup_date_format(self):
        """An invalid pickup date format should be rejected."""

        data = self.booking_data()
        data['pickup_date'] = 'invalid-date'

        request = self.create_request(data)

        response = hire_motorbike(request, self.bike.id)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Booking.objects.count(), 0)

    def test_reject_invalid_return_date_format(self):
        """An invalid return date format should be rejected."""

        data = self.booking_data()
        data['return_date'] = 'invalid-date'

        request = self.create_request(data)

        response = hire_motorbike(request, self.bike.id)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Booking.objects.count(), 0)

