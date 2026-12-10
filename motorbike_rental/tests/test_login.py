
from datetime import date

from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import AnonymousUser
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.middleware import SessionMiddleware
from django.test import RequestFactory, TestCase

from motorbike_rental.models import bikeuser
from motorbike_rental.views import login_view


class LoginTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()
        self.user = self.create_user()

    def create_user(self):
        return bikeuser.objects.create(
            username='newrider',
            first_name='John',
            last_name='Smith',
            email='john@example.com',
            address='10 High Street',
            password=make_password('SecurePassword123!'),
            phone_number='07123456789',
            date_of_birth=date(1995, 5, 10),
            driving_licence_number='SMITH123456AB9CD',
            role='customer'
        )

    def create_request(self, method='POST', data=None):
        if method == 'POST':
            request = self.factory.post(
                '/motorbike_rental/login/',
                data or {}
            )
        else:
            request = self.factory.get('/motorbike_rental/login/')

        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)
        request.session.save()

        request.user = AnonymousUser()
        request._messages = FallbackStorage(request)

        return request

    def test_successful_login_with_email(self):
        """A registered user should log in using their email."""

        request = self.create_request(data={
            'email': 'JOHN@EXAMPLE.COM',
            'password': 'SecurePassword123!'
        })

        response = login_view(request)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.url,
            '/motorbike_rental/go_dashboard'
        )

        self.assertEqual(
            request.session['bikeuser_id'],
            self.user.id
        )
        self.assertEqual(
            request.session['bikeuser_username'],
            'newrider'
        )
        self.assertEqual(
            request.session['bikeuser_role'],
            'customer'
        )

    def test_reject_incorrect_password(self):
        """An incorrect password should not authenticate the user."""

        request = self.create_request(data={
            'email': 'john@example.com',
            'password': 'WrongPassword123!'
        })

        response = login_view(request)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.url,
            '/motorbike_rental/go_signin'
        )
        self.assertNotIn('bikeuser_id', request.session)

    def test_reject_unknown_email(self):
        """An unregistered email should not authenticate."""

        request = self.create_request(data={
            'email': 'unknown@example.com',
            'password': 'SecurePassword123!'
        })

        response = login_view(request)

        self.assertEqual(response.status_code, 302)
        self.assertNotIn('bikeuser_id', request.session)

    def test_reject_empty_email(self):
        """An empty email should be rejected."""

        request = self.create_request(data={
            'email': '',
            'password': 'SecurePassword123!'
        })

        response = login_view(request)

        self.assertEqual(response.status_code, 302)
        self.assertNotIn('bikeuser_id', request.session)

    def test_reject_empty_password(self):
        """An empty password should be rejected."""

        request = self.create_request(data={
            'email': 'john@example.com',
            'password': ''
        })

        response = login_view(request)

        self.assertEqual(response.status_code, 302)
        self.assertNotIn('bikeuser_id', request.session)

    def test_get_request_displays_login_page(self):
        """A GET request should display the login page."""

        request = self.create_request(method='GET')

        response = login_view(request)

        self.assertEqual(response.status_code, 200)

    def test_logged_in_user_redirected_to_index(self):
        """An authenticated session should bypass the login page."""

        request = self.create_request(method='GET')
        request.session['bikeuser_id'] = self.user.id

        response = login_view(request)

        self.assertEqual(response.status_code, 302)
