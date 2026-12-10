

# python manage.py test motorbike_rental.tests.test_models --verbosity=2

from datetime import date
from decimal import Decimal

from django.test import TestCase

from motorbike_rental.models import (
    tblmotorbike,
    motorbike,
    bikeuser,
    Booking,
)


class MotorbikeModelTest(TestCase):
    """Automated tests for motorbike models."""

    def setUp(self):
        self.bike = tblmotorbike.objects.create(
            bike_make="Honda",
            bike_model="CB500",
            bike_year="2024",
            bike_imgsrc="honda.jpg",
            bike_plate_number="AB24XYZ",
            bike_daily_rate=Decimal("75.00"),
        )

    def test_motorbike_creation(self):
        self.assertEqual(self.bike.bike_make, "Honda")
        self.assertEqual(self.bike.bike_model, "CB500")
        self.assertEqual(self.bike.bike_year, "2024")

    def test_default_bike_status(self):
        self.assertEqual(self.bike.bike_status, "available")

    def test_bike_daily_rate(self):
        self.assertEqual(
            self.bike.bike_daily_rate,
            Decimal("75.00")
        )

    def test_motorbike_string_representation(self):
        self.assertEqual(
            str(self.bike),
            "Honda CB5002024 honda.jpg"
        )


class MotorbikeCatalogueTest(TestCase):
    """Tests for the separate motorbike catalogue model."""

    def test_motorbike_creation(self):
        bike = motorbike.objects.create(
            bike_make="Yamaha",
            bike_model="MT07",
            bike_year="2023",
            bike_imgsrc="yamaha.jpg",
        )

        self.assertEqual(bike.bike_make, "Yamaha")
        self.assertEqual(bike.bike_model, "MT07")


class BikeUserModelTest(TestCase):
    """Automated tests for customer and staff accounts."""

    def setUp(self):
        self.user = bikeuser.objects.create(
            first_name="John",
            last_name="Smith",
            email="john@example.com",
            username="johnsmith",
        )

    def test_user_creation(self):
        self.assertEqual(self.user.first_name, "John")
        self.assertEqual(self.user.last_name, "Smith")

    def test_default_user_role(self):
        self.assertEqual(self.user.role, "customer")

    def test_default_verification_status(self):
        self.assertFalse(self.user.is_verified)

    def test_user_string_representation(self):
        self.assertEqual(str(self.user), "John Smith")

    def test_staff_role(self):
        self.user.role = "staff"
        self.user.save()

        self.assertEqual(self.user.role, "staff")

    def test_admin_role(self):
        self.user.role = "admin"
        self.user.save()

        self.assertEqual(self.user.role, "admin")


class BookingModelTest(TestCase):
    """Automated tests for motorbike bookings."""

    def setUp(self):

        self.user = bikeuser.objects.create(
            first_name="John",
            last_name="Smith",
            username="johnsmith",
            email="john@example.com",
        )

        self.bike = tblmotorbike.objects.create(
            bike_make="Honda",
            bike_model="CB500",
            bike_year="2024",
            bike_imgsrc="honda.jpg",
            bike_plate_number="AB24XYZ",
            bike_daily_rate=Decimal("75.00"),
        )

        self.booking = Booking.objects.create(
            rentaluser=self.user,
            motorbike=self.bike,
            pickup_date=date(2026, 12, 10),
            return_date=date(2026, 12, 12),
            total_days=3,
            total_price=Decimal("225.00"),
        )

    def test_booking_creation(self):
        self.assertEqual(
            self.booking.rentaluser,
            self.user
        )

        self.assertEqual(
            self.booking.motorbike,
            self.bike
        )

    def test_default_booking_status(self):
        self.assertEqual(
            self.booking.booking_status,
            "pending"
        )

    def test_default_hiring_status(self):
        self.assertEqual(
            self.booking.hiring_status,
            "request"
        )

    def test_default_verification_statuses(self):
        self.assertFalse(self.booking.licence_verified)
        self.assertFalse(self.booking.age_verified)
        self.assertFalse(self.booking.identity_verified)
        self.assertFalse(self.booking.payment_verified)

    def test_default_payment_amount(self):
        self.assertEqual(
            self.booking.payment_amount,
            Decimal("0")
        )

    def test_booking_reference_generation(self):
        self.assertIsNotNone(
            self.booking.booking_reference
        )

        self.assertTrue(
            self.booking.booking_reference.startswith("BK-")
        )

        self.assertEqual(
            len(self.booking.booking_reference),
            11
        )

    def test_booking_reference_is_unique(self):
        second_booking = Booking.objects.create(
            rentaluser=self.user,
            motorbike=self.bike,
            pickup_date=date(2026, 12, 15),
            return_date=date(2026, 12, 16),
            total_days=2,
            total_price=Decimal("150.00"),
        )

        self.assertNotEqual(
            self.booking.booking_reference,
            second_booking.booking_reference
        )

    def test_booking_string_representation(self):
        self.assertEqual(
            str(self.booking),
            "johnsmith - CB500"
        )

    def test_booking_date_is_generated(self):
        self.assertIsNotNone(
            self.booking.booking_date
        )

    def test_booking_status_can_be_updated(self):
        self.booking.booking_status = "approved"
        self.booking.save()

        self.booking.refresh_from_db()

        self.assertEqual(
            self.booking.booking_status,
            "approved"
        )

    def test_booking_total_price(self):
        self.assertEqual(
            self.booking.total_price,
            Decimal("225.00")
        )
