from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

class AccountsTests(TestCase):

    def setUp(self):
        self.username = 'testuser'
        self.password = 'testpassword'
        self.user = get_user_model().objects.create_user(username=self.username, password=self.password)

    def test_login_view(self):
        response = self.client.post(reverse('login'), {'username': self.username, 'password': self.password})
        self.assertEqual(response.status_code, 302)  # Check for redirect after successful login
        self.assertRedirects(response, reverse('dashboard'))

    def test_registration_view(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'newpassword',
            'password2': 'newpassword'
        })
        self.assertEqual(response.status_code, 302)  # Check for redirect after successful registration
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(get_user_model().objects.filter(username='newuser').exists())

    def test_dashboard_view(self):
        self.client.login(username=self.username, password=self.password)
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)  # Check if dashboard is accessible
        self.assertContains(response, 'Welcome to your dashboard')  # Check for specific content in the dashboard page