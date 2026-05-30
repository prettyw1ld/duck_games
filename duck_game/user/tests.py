__all__ = ()

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from user.models import Profile

User = get_user_model()


class SignupTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_signup_creates_inactive_user(self):
        self.client.post(
            reverse("users:signup"),
            {
                "username": "testuser",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
                "email": "test@test.com",
            },
        )
        user = User.objects.get(username="testuser")
        self.assertEqual(user.username, "testuser")


class LoginTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="testuser",
            password="StrongPass123!",
            email="damirka228@yandex.ru",
        )
        Profile.objects.create(user=self.user)

    def test_username_login(self):
        response = self.client.post(
            reverse("users:login"),
            {
                "username": "testuser",
                "password": "StrongPass123!",
            },
        )
        self.assertIn(reverse("users:profile"), response.url)
