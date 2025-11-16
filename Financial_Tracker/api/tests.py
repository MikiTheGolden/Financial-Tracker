# Authors:
# Aleksandar Trajković 0071/2022
# Mihajlo Urošević 0244/2022

from django.contrib import auth
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from webapp.models import Korisnik, RegKorisnik, PruzalacUsluga


# Create your tests here.
class UrlTests(TestCase):
    def test_login(self):
        url = reverse("login_view")
        self.assertEqual(url, "/api/login")

    def test_register_regular_user(self):
        url = reverse("register_api")
        self.assertEqual(url, "/api/register")

    def test_logout(self):
        url = reverse("logout_view")
        self.assertEqual(url, "/api/logout")

    def test_register_service_provider(self):
        url = reverse("register_provider_api")
        self.assertEqual(url, "/api/register_provider")

class AuthenticationTests(TestCase):
    def user_has_active_session(self, user):
        sessions = Session.objects.filter(expire_date__gte=timezone.now())
        for session in sessions:
            data = session.get_decoded()
            if str(user.pk) == data.get('_auth_user_id'):
                return True
        return False

    def test_login_registered_user(self):
        tests = [
            {
                "username": "testuser",
                "password": "a@h25d1",
                "email": "testuser@example.com",
                "success": False,
            },
            {
                "username": "test",
                "password": "a@h25d1",
                "email": "testuser@example.com",
                "success": False,
            },
            {
                "username": "testuser",
                "password": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": True,
                "alert": "Uspesan log in"
            },
        ]

        for test in tests:
            if test["success"]:
                user = Korisnik.objects.create(kime=test["username"], lozinka=test["password"], email=test["email"])
                user.save()
                registered_user = RegKorisnik.objects.create(kime=user)
                registered_user.save()
                duser = User.objects.create_user(username=user.kime, email=user.email, password=user.lozinka)
                duser.save()

            response = self.client.post(reverse("login_view"), {"username": test["username"], "password": test["password"]}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
            if test["success"]:
                self.assertEqual(response.status_code, 200)
            else:
                self.assertNotEqual(response.status_code, 200)
            user = auth.get_user(response.wsgi_request)
            self.assertEqual(user.is_authenticated, test["success"])

    def test_register_registered_user(self):
        tests = [
            {
                "username": "testuser",
                "password": "a@h25d1y9kafSG_",
                "password_check": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": True,
            },
            {
                "username": "testuser",
                "password": "a@h25d1y9kafSG_",
                "password_check": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": False,
                "duplicate": True
            },
            {
                "username": "",
                "password": "a@h25d1",
                "password_check": "a@h25d1",
                "email": "testuser@example.com",
                "success": False,
                "duplicate": False
            },
            {
                "username": "test",
                "password": "a@h25d1",
                "password_check": "a@h2",
                "email": "testuser@example.com",
                "success": False,
                "duplicate": False
            },
            {
                "username": "test",
                "password": "",
                "password_check": "",
                "email": "testuser@example.com",
                "success": False,
                "duplicate": False
            },
            {
                "username": "test",
                "password": "a@h25",
                "password_check": "a@h25",
                "email": "test@example.com",
                "success": True,
            },
        ]

        for test in tests:
            response = self.client.post(reverse("register_api"),
                                        {"kime": test["username"], "lozinka": test["password"], "check_password": test["password_check"], "email": test["email"]},
                                        HTTP_X_REQUESTED_WITH='XMLHttpRequest')
            if test["success"]:
                self.assertEqual(response.status_code, 200)
                self.assertGreater(RegKorisnik.objects.filter(kime=test["username"]).count(), 0)
                self.assertGreater(Korisnik.objects.filter(kime=test["username"]).count(), 0)
                self.assertGreater(User.objects.filter(username=test["username"]).count(), 0)
            else:
                self.assertNotEqual(response.status_code, 200)
                if not test["duplicate"]:
                    self.assertEqual(RegKorisnik.objects.filter(kime=test["username"]).count(), 0)
                    self.assertEqual(Korisnik.objects.filter(kime=test["username"]).count(), 0)
                    self.assertEqual(User.objects.filter(username=test["username"]).count(), 0)

    def test_register_provider(self):
        tests = [
            {
                "username": "testuser",
                "name": "testman",
                "password": "a@h25d1y9kafSG_",
                "password_check": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": True,
            },
            {
                "username": "testuser",
                "name": "tester",
                "password": "a@h25d1y9kafSG_",
                "password_check": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": False,
                "duplicate": True
            },
            {
                "username": "tester",
                "name": "testman",
                "password": "a@h25d1y9kafSG_",
                "password_check": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": False,
                "duplicate": True
            },
            {
                "username": "",
                "name": "test1",
                "password": "a@h25d1",
                "password_check": "a@h25d1",
                "email": "testuser@example.com",
                "success": False,
                "duplicate": False
            },
            {
                "username": "test",
                "name": "",
                "password": "a@h25d1",
                "password_check": "a@h2",
                "email": "testuser@example.com",
                "success": False,
                "duplicate": False
            },
            {
                "username": "test",
                "name": "test2",
                "password": "",
                "password_check": "",
                "email": "testuser@example.com",
                "success": False,
                "duplicate": False
            },
            {
                "username": "test",
                "name": "test3",
                "password": "a@h25",
                "password_check": "a@h25",
                "email": "test@example.com",
                "success": True,
            },
        ]

        for test in tests:
            response = self.client.post(reverse("register_provider_api"),
                                        {"kime": test["username"], "lozinka": test["password"], "check_password": test["password_check"], "email": test["email"], "naziv": test["name"]},
                                        HTTP_X_REQUESTED_WITH='XMLHttpRequest')
            if test["success"]:
                self.assertEqual(response.status_code, 200)
                self.assertGreater(PruzalacUsluga.objects.filter(kime=test["username"]).count(), 0)
                self.assertGreater(Korisnik.objects.filter(kime=test["username"]).count(), 0)
                self.assertGreater(User.objects.filter(username=test["username"]).count(), 0)
            else:
                self.assertNotEqual(response.status_code, 200)
                if not test["duplicate"]:
                    self.assertEqual(PruzalacUsluga.objects.filter(kime=test["username"]).count(), 0)
                    self.assertEqual(Korisnik.objects.filter(kime=test["username"]).count(), 0)
                    self.assertEqual(User.objects.filter(username=test["username"]).count(), 0)