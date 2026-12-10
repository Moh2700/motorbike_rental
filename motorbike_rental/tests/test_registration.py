
from datetime import date

from django.contrib.auth.hashers import check_password
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.middleware import SessionMiddleware

from django.test import RequestFactory, TestCase
from django.contrib.auth.models import AnonymousUser

from motorbike_rental.models import bikeuser
from motorbike_rental.views import registeruser


class RegistrationTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

    def test_reject_empty_password(self):
        """An empty password should not create an account."""

        request = self.create_request(
            data=self.registration_data(userpassword='')
        )

        response = registeruser(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(bikeuser.objects.count(), 0)
    
    def create_request(self, method='POST', data=None):
        if method == 'POST':
            request = self.factory.post('/', data or {})
        else:
            request = self.factory.get('/')

        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)
        request.session.save()

        request.user = AnonymousUser()
        request._messages = FallbackStorage(request)

        return request

    def registration_data(self, **overrides):
        data = {
            'username': 'newrider',
            'first_name': 'John',
            'last_name': 'Smith',
            'email': 'john@example.com',
            'address': '10 High Street',
            'userpassword': 'SecurePassword123!',
            'phone_number': '07123456789',
            'date_of_birth': '1995-05-10',
            'driving_licence_number': 'SMITH123456AB9CD',
        }

        data.update(overrides)
        return data

    def create_existing_user(self, username):
        return bikeuser.objects.create(
            username=username,
            first_name='Existing',
            last_name='Customer',
            email='existing@example.com',
            address='20 High Street',
            password='existing-password',
            phone_number='07111111111',
            date_of_birth=date(1990, 1, 1),
            driving_licence_number='EXIST123456AB9CD',
            role='customer'
        )

    def test_register_new_customer(self):
        """A new customer should be registered successfully."""

        request = self.create_request(
            data=self.registration_data()
        )

        response = registeruser(request)

        self.assertEqual(response.status_code, 302)

        user = bikeuser.objects.get(username='newrider')

        self.assertEqual(user.first_name, 'John')
        self.assertEqual(user.last_name, 'Smith')
        self.assertEqual(user.role, 'customer')

        self.assertTrue(
            check_password('SecurePassword123!', user.password)
        )

    def test_reject_existing_username(self):
        """An existing username should not be registered again."""

        self.create_existing_user('newrider')

        request = self.create_request(
            data=self.registration_data()
        )

        response = registeruser(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(bikeuser.objects.count(), 1)

    def test_reject_username_with_different_case(self):
        """Username checking should be case-insensitive."""

        self.create_existing_user('NewRider')

        request = self.create_request(
            data=self.registration_data(username='newrider')
        )

        response = registeruser(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(bikeuser.objects.count(), 1)

    def test_reject_empty_username(self):
        """An empty username should not create an account."""

        request = self.create_request(
            data=self.registration_data(username='')
        )

        response = registeruser(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(bikeuser.objects.count(), 0)

    def test_get_request_does_not_register_customer(self):
        """A GET request should not create a customer."""

        request = self.create_request(method='GET')

        response = registeruser(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(bikeuser.objects.count(), 0)

    def test_customer_cannot_register_as_admin(self):
        """Submitted roles must not override the customer role."""

        request = self.create_request(
            data=self.registration_data(role='admin')
        )

        response = registeruser(request)

        self.assertEqual(response.status_code, 302)

        user = bikeuser.objects.get(username='newrider')

        self.assertEqual(user.role, 'customer')
