from django.contrib.auth.hashers import check_password, make_password
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Users


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class AccountsFlowTests(TestCase):
    def test_registration_sends_confirmation_email(self):
        # Registration should create the account and send a confirmation email.
        response = self.client.post(
            reverse('register'),
            {
                'username': 'kabir',
                'email': 'kabir@example.com',
                'password': 'StrongPass123!',
                'confirm_password': 'StrongPass123!',
            },
        )

        user = Users.objects.get(username='kabir')

        self.assertRedirects(response, reverse('email_confirmation_sent'))
        self.assertFalse(user.is_email_verified)
        self.assertTrue(user.email_verification_token)
        self.assertIn('Student', user.get_role_names())
        self.assertEqual(len(mail.outbox), 1)

    def test_login_requires_verified_email(self):
        # Even with the correct password, login must fail before email confirmation.
        user = Users.objects.create(
            username='student',
            email='student@example.com',
            password=make_password('StrongPass123!'),
        )

        response = self.client.post(
            reverse('login'),
            {'username': 'student', 'password': 'StrongPass123!'},
        )

        user.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('user_id', self.client.session)
        self.assertTrue(user.email_verification_token)
        self.assertEqual(len(mail.outbox), 1)

    def test_email_confirmation_allows_login(self):
        # Clicking the confirmation link should verify the user.
        user = Users.objects.create(
            username='teacher',
            email='teacher@example.com',
            password=make_password('StrongPass123!'),
        )
        token = user.generate_email_verification_token()

        response = self.client.get(reverse('confirm_email', args=[token]))

        user.refresh_from_db()

        self.assertRedirects(response, reverse('login'))
        self.assertTrue(user.is_email_verified)
        self.assertEqual(user.email_verification_token, '')

    def test_reset_password_flow_updates_password(self):
        # Reset password should issue a token and allow a new password to be saved.
        user = Users.objects.create(
            username='reset-user',
            email='reset@example.com',
            password=make_password('StrongPass123!'),
            is_email_verified=True,
        )

        self.client.post(reverse('forgot_password'), {'email': user.email})
        user.refresh_from_db()
        response = self.client.post(
            reverse('reset_password', args=[user.reset_password_token]),
            {
                'password': 'NewStrongPass123!',
                'confirm_password': 'NewStrongPass123!',
            },
        )

        user.refresh_from_db()

        self.assertRedirects(response, reverse('login'))
        self.assertEqual(user.reset_password_token, '')
        self.assertTrue(check_password('NewStrongPass123!', user.password))

    def test_change_password_updates_current_user_password(self):
        # Change password needs the current password because the user is logged in.
        user = Users.objects.create(
            username='active-user',
            email='active@example.com',
            password=make_password('StrongPass123!'),
            is_email_verified=True,
        )

        session = self.client.session
        session['user_id'] = user.id
        session['username'] = user.username
        session.save()

        response = self.client.post(
            reverse('change_password'),
            {
                'old_password': 'StrongPass123!',
                'new_password': 'AnotherStrong123!',
                'confirm_password': 'AnotherStrong123!',
            },
        )

        user.refresh_from_db()

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(check_password('AnotherStrong123!', user.password))
