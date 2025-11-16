# Authors:
# Aleksandar Trajković 0071/2022
# Mihajlo Urošević 0244/2022
import datetime
import os
from time import sleep

from django.contrib.auth import logout, login
from django.contrib.auth.models import User
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import TestCase
from django.urls import reverse
from selenium import webdriver
from selenium.common import TimeoutException
from selenium.webdriver import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions

from Financial_Tracker import settings
from api.models import Valuta, Kategorija
from webapp.models import Korisnik, RegKorisnik, PruzalacUsluga, Usluga, Pretplata, Dugovanje, Transakcija, Racun, \
    TipTransakcija, TipRacun


class UrlTests(TestCase):
    def test_login(self):
        urls = ["", "/home", "/login", "/abc", "/accounts", reverse("login")]
        for url in urls:
            response = self.client.get(url, follow=True)
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(response, 'any_user_login_page.html')

        url = reverse("login")
        self.assertEqual(url, "/login")

    def test_register_regular_user(self):
        urls = ["/register", reverse("register")]
        for url in urls:
            response = self.client.get(url, follow=True)
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(response, 'user_registration.html')

        url = reverse("register")
        self.assertEqual(url, "/register")

    def test_register_provider(self):
        urls = ["/registerprovider", reverse("register_provider")]
        for url in urls:
            response = self.client.get(url, follow=True)
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(response, 'provider_registration.html')

        url = reverse("register_provider")
        self.assertEqual(url, "/registerprovider")

geckodriver_path = os.path.join(settings.BASE_DIR, "drivers", "geckodriver.exe")

class AuthenticationTests(StaticLiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        firefox_options = Options()
        firefox_options.headless = True
        cls.driver = webdriver.Firefox(options=firefox_options, service=FirefoxService(executable_path=geckodriver_path))
        cls.driver.implicitly_wait(5)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()
        super().tearDownClass()

    def test_login_registered_user(self):
        tests = [
            {
                "username": "testuser",
                "password": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": True,
                "alert": "Uspesan log in"
            },
            {
                "username": "testuser",
                "password": "a@h25d1",
                "email": "testuser@example.com",
                "success": False,
                "alert": "Greska: Korisničko ime ili lozinka su nerpavilni."
            },
            {
                "username": "test",
                "password": "a@h25d1",
                "email": "testuser@example.com",
                "success": False,
                "alert": "Greska: Korisničko ime ili lozinka su nerpavilni."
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

            self.driver.get(f'{self.live_server_url}{reverse("login")}')

            username_input = self.driver.find_element(By.NAME, "username")
            password_input = self.driver.find_element(By.NAME, "password")
            username_input.send_keys(test["username"])
            password_input.send_keys(test["password"])

            submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            submit_button.click()

            wait = WebDriverWait(self.driver, 5)
            alert = wait.until(expected_conditions.alert_is_present())
            self.assertIn(test["alert"], alert.text)
            alert.accept()
            if test["success"]:
                wait.until(expected_conditions.url_contains("/accounts"))
                self.assertIn("/accounts", self.driver.current_url)
            self.driver.delete_all_cookies() # logout

    def test_register_registered_user(self):
        tests = [
            {
                "username": "testuser",
                "password": "a@h25d1y9kafSG_",
                "password_check": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": True,
                "alert": "Uspesno registrovanje"
            },
            {
                "username": "testuser",
                "password": "a@h25d1y9kafSG_",
                "password_check": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": False,
                "alert": "Greska: Korisnik with this Kime already exists."
            },
            {
                "username": "",
                "password": "a@h25d1",
                "password_check": "a@h25d1",
                "email": "testuser@example.com",
                "success": False,
                "alert": ""
            },
            {
                "username": "test",
                "password": "a@h25d1",
                "password_check": "a@h2",
                "email": "testuser@example.com",
                "success": False,
                "alert": "Greska: Lozinka i potvrda lozinke moraju biti isti"
            },
            {
                "username": "test",
                "password": "",
                "password_check": "",
                "email": "testuser@example.com",
                "success": False,
                "alert": ""
            },
            {
                "username": "test",
                "password": "a@h25",
                "password_check": "a@h25",
                "email": "test@example.com",
                "success": True,
                "alert": "Uspesno registrovanje"
            },
        ]

        for test in tests:

            self.driver.get(f'{self.live_server_url}{reverse("register")}')

            username_input = self.driver.find_element(By.NAME, "kime")
            email_input = self.driver.find_element(By.NAME, "email")
            password_input = self.driver.find_element(By.NAME, "lozinka")
            password_repeat_input = self.driver.find_element(By.NAME, "check_password")
            username_input.send_keys(test["username"])
            email_input.send_keys(test["email"])
            password_input.send_keys(test["password"])
            password_repeat_input.send_keys(test["password_check"])

            submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            submit_button.click()

            wait = WebDriverWait(self.driver, 5)
            try:
                alert = wait.until(expected_conditions.alert_is_present())
                self.assertIn(test["alert"], alert.text)
                alert.accept()
            except TimeoutException:
                self.assertFalse(test["success"])
                username_vm = username_input.get_attribute("validationMessage")
                email_vm = email_input.get_attribute("validationMessage")
                password_vm = password_input.get_attribute("validationMessage")
                password_repeat_vm = password_repeat_input.get_attribute("validationMessage")
                self.assertTrue(any([username_vm, email_vm, password_vm, password_repeat_vm]))

            if test["success"]:
                wait.until(expected_conditions.url_contains("/login"))
                self.assertIn("/login", self.driver.current_url)

    def test_register_provider(self):
        tests = [
            {
                "username": "testuser",
                "name": "testman",
                "password": "a@h25d1y9kafSG_",
                "password_check": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": True,
                "alert": "Uspesno registrovanje"
            },
            {
                "username": "testuser",
                "name": "tester",
                "password": "a@h25d1y9kafSG_",
                "password_check": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": False,
                "alert": "Greska: Korisnik with this Kime already exists."
            },
            {
                "username": "tester",
                "name": "testman",
                "password": "a@h25d1y9kafSG_",
                "password_check": "a@h25d1y9kafSG_",
                "email": "testuser@example.com",
                "success": False,
                "alert": "Greska: Pružalac usluga sa datim nazivom već postoji"
            },
            {
                "username": "",
                "name": "test",
                "password": "a@h25d1",
                "password_check": "a@h25d1",
                "email": "testuser@example.com",
                "success": False,
                "alert": ""
            },
            {
                "username": "testing",
                "name": "",
                "password": "a@h25d1",
                "password_check": "a@h25d1",
                "email": "testuser@example.com",
                "success": False,
                "alert": ""
            },
            {
                "username": "test",
                "name": "test1",
                "password": "a@h25d1",
                "password_check": "a@h2",
                "email": "testuser@example.com",
                "success": False,
                "alert": "Greska: Lozinka i potvrda lozinke moraju biti isti"
            },
            {
                "username": "test",
                "name": "test2",
                "password": "",
                "password_check": "",
                "email": "testuser@example.com",
                "success": False,
                "alert": ""
            },
            {
                "username": "test",
                "name": "test3",
                "password": "a@h25",
                "password_check": "a@h25",
                "email": "test@example.com",
                "success": True,
                "alert": "Uspesno registrovanje"
            },
        ]

        for test in tests:

            self.driver.get(f'{self.live_server_url}{reverse("register_provider")}')

            username_input = self.driver.find_element(By.NAME, "kime")
            name_input = self.driver.find_element(By.NAME, "naziv")
            email_input = self.driver.find_element(By.NAME, "email")
            password_input = self.driver.find_element(By.NAME, "lozinka")
            password_repeat_input = self.driver.find_element(By.NAME, "check_password")
            username_input.send_keys(test["username"])
            name_input.send_keys(test["name"])
            email_input.send_keys(test["email"])
            password_input.send_keys(test["password"])
            password_repeat_input.send_keys(test["password_check"])

            submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            submit_button.click()

            wait = WebDriverWait(self.driver, 5)
            try:
                alert = wait.until(expected_conditions.alert_is_present())
                self.assertIn(test["alert"], alert.text)
                alert.accept()
            except TimeoutException:
                self.assertFalse(test["success"])
                username_vm = username_input.get_attribute("validationMessage")
                name_vm = name_input.get_attribute("validationMessage")
                email_vm = email_input.get_attribute("validationMessage")
                password_vm = password_input.get_attribute("validationMessage")
                password_repeat_vm = password_repeat_input.get_attribute("validationMessage")
                self.assertTrue(any([username_vm, name_vm, email_vm, password_vm, password_repeat_vm]))

            if test["success"]:
                wait.until(expected_conditions.url_contains("/login"))
                self.assertIn("/login", self.driver.current_url)

class ServiceProviderTests(StaticLiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        firefox_options = Options()
        firefox_options.headless = True
        cls.driver = webdriver.Firefox(options=firefox_options,
                                       service=FirefoxService(executable_path=geckodriver_path))
        cls.driver.implicitly_wait(5)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()
        super().tearDownClass()

    def setUp(self):
        if Korisnik.objects.count() == 0:
            user = Korisnik.objects.create(kime="tester", lozinka="password", email="test@test.com")
            user.save()
            self.provider = PruzalacUsluga.objects.create(kime=user, naziv="Tester")
            self.provider.save()
            duser = User.objects.create_user(username=user.kime, email=user.email, password=user.lozinka)
            duser.save()
        else:
            user = Korisnik.objects.get(kime="tester")

        self.driver.get(f'{self.live_server_url}{reverse("login")}')
        username = self.driver.find_element(By.NAME, "username")
        password = self.driver.find_element(By.NAME, "password")
        username.send_keys(user.kime)
        password.send_keys(user.lozinka)
        submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_button.click()
        wait = WebDriverWait(self.driver, 5)
        alert = wait.until(expected_conditions.alert_is_present())
        alert.accept()

    def test_add_service(self):
        tests = [
            {
                "name": "test1",
                "price": 1000,
                "times": 3,
                "period": "pm",
                "success": True,
            },
            {
                "name": "test1",
                "price": 1000,
                "times": 3,
                "period": "pm",
                "duplicate": True,
                "success": False,
            },
            {
                "name": "",
                "price": 1000,
                "times": 3,
                "period": "pm",
                "duplicate": False,
                "success": False,
            },
            {
                "name": "test2",
                "price": "",
                "times": 3,
                "period": "pm",
                "duplicate": False,
                "success": False,
            },
            {
                "name": "test3",
                "price": 2000,
                "times": "",
                "period": "pm",
                "success": False,
                "duplicate": False,
            },
            {
                "name": "test3",
                "price": 2000,
                "times": 5,
                "period": "",
                "duplicate": False,
                "success": False,
            }
        ]

        for test in tests:
            self.driver.get(f'{self.live_server_url}{reverse("new_service")}')

            name_input = self.driver.find_element(By.NAME, "naziv")
            price_input = self.driver.find_element(By.NAME, "cena")
            times_input = self.driver.find_element(By.NAME, "puta")
            period_input = self.driver.find_element(By.NAME, "period")
            name_input.send_keys(test["name"])
            price_input.send_keys(test["price"])
            times_input.send_keys(test["times"])
            period_input.send_keys(test["period"])

            submit_button = self.driver.find_element(By.CLASS_NAME, "addButton")
            submit_button.click()

            wait = WebDriverWait(self.driver, 5)
            try:
                alert = wait.until(expected_conditions.alert_is_present())
                alert.accept()
            except TimeoutException:
                self.assertFalse(test["success"])
                name_vm = name_input.get_attribute("validationMessage")
                price_vm = price_input.get_attribute("validationMessage")
                times_vm = times_input.get_attribute("validationMessage")
                period_vm = period_input.get_attribute("validationMessage")
                self.assertTrue(any([price_vm, name_vm, times_vm, period_vm]))

            if test["success"]:
                wait.until(expected_conditions.url_contains(reverse("services_list")))
                self.assertIn("/services", self.driver.current_url)
                self.assertGreater(Usluga.objects.filter(naziv=test["name"]).count(), 0)
            elif not test["duplicate"]:
                self.assertEqual(Usluga.objects.filter(naziv=test["name"]).count(), 0)

    def test_delete_service(self):
        tests = [True, False]
        for test in tests:
            Usluga.objects.create(naziv="test_delete", cena=1000, puta=1, period="pm", kime=self.provider.kime)
            self.driver.get(f'{self.live_server_url}{reverse("services_list")}')
            delete_button = self.driver.find_element(By.CLASS_NAME, "deleteButton")
            delete_button.click()

            wait = WebDriverWait(self.driver, 5)
            confirm = wait.until(expected_conditions.alert_is_present())
            if test:
                confirm.accept()
                alert = wait.until(expected_conditions.alert_is_present())
                alert.accept()
                self.assertEqual(Usluga.objects.filter(naziv="test_delete").count(), 0)
            else:
                confirm.dismiss()
                self.assertEqual(Usluga.objects.filter(naziv="test_delete").count(), 1)

    def test_reject_payment(self):
        service = Usluga.objects.create(naziv="test_reject", cena=1000, puta=1, period="pm", kime=self.provider.kime)
        subscriber = Korisnik.objects.create(kime="subscriber", lozinka="password", email="subscriber@example.com")
        srk = RegKorisnik.objects.create(kime=subscriber)
        if Valuta.objects.count() == 0:
            Valuta.objects.create(idval=1, naziv="RSD")
            TipTransakcija.objects.create(idtip_transakcija=1, naziv="Rashod")
            TipRacun.objects.create(idtip_racun=1, naziv="Keš")
        account = Racun.objects.create(kime=srk, naziv="test_account", stanje=0, idval_id=1, tip_id=1)
        subscription = Pretplata.objects.create(kime=srk, idusl=service, datum=datetime.date.today(), cena=service.cena)
        category = Kategorija.objects.create(naziv="test_category")
        transaction = Transakcija.objects.create(racsa=account, datum=datetime.date.today(), idval_id=1, iznos=1000, idkat=category, tip=TipTransakcija.objects.get(naziv__iexact="rashod"))
        deadline = Dugovanje.objects.create(idpre=subscription, cena=service.cena, datum=datetime.date.today(), rbr=1, idtra=transaction)

        self.driver.get(f'{self.live_server_url}{reverse("service_subs", args=[service.idusl])}')
        deny_button = self.driver.find_element(By.CLASS_NAME, "deleteButton")
        deny_button.click()

        wait = WebDriverWait(self.driver, 5)
        prompt = wait.until(expected_conditions.alert_is_present())
        message = "Test rejection message"
        prompt.send_keys(message)
        prompt.accept()

        alert = wait.until(expected_conditions.alert_is_present())
        alert.accept()

        self.assertEqual(Dugovanje.objects.get(iddug=deadline.iddug).poruka, message)
        self.assertEqual(Dugovanje.objects.get(iddug=deadline.iddug).idtra, None)

    def test_accept_payment(self):
        service = Usluga.objects.create(naziv="test_confirm", cena=1000, puta=1, period="pm", kime=self.provider.kime)
        subscriber = Korisnik.objects.create(kime="subscriber", lozinka="password", email="subscriber@example.com")
        srk = RegKorisnik.objects.create(kime=subscriber)
        if Valuta.objects.count() == 0:
            Valuta.objects.create(idval=1, naziv="RSD")
            TipTransakcija.objects.create(idtip_transakcija=1, naziv="Rashod")
            TipRacun.objects.create(idtip_racun=1, naziv="Keš")
        account = Racun.objects.create(kime=srk, naziv="test_account", stanje=0, idval_id=1, tip_id=1)
        subscription = Pretplata.objects.create(kime=srk, idusl=service, datum=datetime.date.today(), cena=service.cena)
        category = Kategorija.objects.create(naziv="test_category")
        transaction = Transakcija.objects.create(racsa=account, datum=datetime.date.today(), idval_id=1, iznos=1000,
                                                 idkat=category, tip=TipTransakcija.objects.get(naziv__iexact="rashod"))
        deadline = Dugovanje.objects.create(idpre=subscription, cena=service.cena, datum=datetime.date.today(), rbr=1,
                                            idtra=transaction)

        self.driver.get(f'{self.live_server_url}{reverse("service_subs", args=[service.idusl])}')
        confirm_button = self.driver.find_element(By.CLASS_NAME, "confirmButton")
        confirm_button.click()

        wait = WebDriverWait(self.driver, 5)
        alert = wait.until(expected_conditions.alert_is_present())
        alert.accept()

        self.assertEqual(Dugovanje.objects.get(iddug=deadline.iddug).poruka, "")
        self.assertNotEqual(Dugovanje.objects.get(iddug=deadline.iddug).idtra, None)

    def test_notify(self):
        service = Usluga.objects.create(naziv="test_notify", cena=1000, puta=1, period="pm", kime=self.provider.kime)
        subscriber = Korisnik.objects.create(kime="subscriber", lozinka="password", email="subscriber@example.com")
        srk = RegKorisnik.objects.create(kime=subscriber)
        subscription = Pretplata.objects.create(kime=srk, idusl=service, datum=datetime.date.today(), cena=service.cena)
        deadline = Dugovanje.objects.create(idpre=subscription, cena=service.cena, datum=datetime.date.today(), rbr=1)

        self.driver.get(f'{self.live_server_url}{reverse("service_subs", args=[service.idusl])}')
        notify_button = self.driver.find_element(By.CLASS_NAME, "editButton")
        notify_button.click()

        wait = WebDriverWait(self.driver, 5)
        alert = wait.until(expected_conditions.alert_is_present())
        alert.accept()

        self.assertNotEqual(Dugovanje.objects.get(iddug=deadline.iddug).poruka, None)
        self.assertEqual(Dugovanje.objects.get(iddug=deadline.iddug).idtra, None)

class AccountTests(StaticLiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        firefox_options = Options()
        firefox_options.headless = True
        cls.driver = webdriver.Firefox(options=firefox_options,service=FirefoxService(executable_path=geckodriver_path))
        cls.driver.implicitly_wait(5)


    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()
        super().tearDownClass()

    def setUp(self):
        self.user = Korisnik.objects.create(kime="tester3", lozinka="password", email="test@test.com")
        self.user.save()
        self.provider = RegKorisnik.objects.create(kime=self.user)
        self.provider.save()
        self.duser = User.objects.create_user(username=self.user.kime, email=self.user.email, password=self.user.lozinka)
        self.duser.save()

        self.driver.get(f'{self.live_server_url}{reverse("login")}')
        username = self.driver.find_element(By.NAME, "username")
        password = self.driver.find_element(By.NAME, "password")
        username.send_keys(self.user.kime)
        password.send_keys(self.user.lozinka)
        submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_button.click()
        wait = WebDriverWait(self.driver, 5)
        alert = wait.until(expected_conditions.alert_is_present())
        alert.accept()

    def tearDown(self):
        accounts = Racun.objects.all()
        for account in accounts:
            account.delete()
        self.provider.delete()
        self.user.delete()
        self.duser.delete()

    def test_add_account(self):
        tests = [
            {
                "name": "acc1",
                "tip": 1,
                "stanje": 5000,
                "valuta": 1,
                "success": True,
                "duplicate": False
            },
            {
                "name": "acc1",
                "tip": 2,
                "stanje": 5000,
                "valuta": 2,
                "success": False,
                "duplicate": True
            },
            {
                "name": "acc2",
                "tip": 1,
                "stanje": 5000,
                "valuta": 1,
                "success": True,
                "duplicate": False
            },
            {
                "name": "acc1",
                "tip": 1,
                "stanje": -1000,
                "valuta": 4,
                "success": False,
                "duplicate": False
            },
            {
                "name": "acc3",
                "tip": 1,
                "stanje": 5000,
                "valuta": 19,
                "success": False,
                "duplicate": False
            },
            {
                "name": "acc1",
                "tip": 5,
                "stanje": 5000,
                "valuta": 1,
                "success": False,
                "duplicate": False
            },
            {
                "name": "naziv",
                "tip": 1,
                "stanje": 5000,
                "valuta": 1,
                "success": True,
                "duplicate": False
            }
        ]


        for test in tests:
            self.driver.get(f'{self.live_server_url}{reverse("new_account")}')

            names_input = self.driver.find_element(By.NAME, "naziv")
            types_input = self.driver.find_element(By.NAME, "tip")
            balance_input = self.driver.find_element(By.NAME, "stanje")
            currency_input = self.driver.find_element(By.NAME, "idval")

            names_input.send_keys(test["name"])
            types_input.send_keys(test["tip"])
            balance_input.send_keys(test["stanje"])
            currency_input.send_keys(test["valuta"])

            submit_button = self.driver.find_element(By.CLASS_NAME, "addButton")
            submit_button.click()

            wait = WebDriverWait(self.driver, 5)

            try:
                alert = wait.until(expected_conditions.alert_is_present())
                alert.accept()
            except TimeoutException:
                self.assertFalse(test["success"])
                name_vm = names_input.get_attribute("validationMessage")
                types_vm = types_input.get_attribute("validationMessage")
                balance_vm = balance_input.get_attribute("validationMessage")
                currency_vm = currency_input.get_attribute("validationMessage")

                self.assertTrue(any([name_vm, types_vm, balance_vm, currency_vm]))

            if test["success"]:
                wait.until(expected_conditions.url_contains(reverse("account_list")))
                self.assertIn("/accounts", self.driver.current_url)
                self.assertGreater(Racun.objects.filter(naziv=test["name"]).count(), 0)
            elif test["duplicate"]:
                self.assertEqual(Racun.objects.filter(naziv=test["name"]).count(), 1)

    def test_delete_account(self):
        tests = [True, False]

        for test in tests:
            racun_tip = TipRacun.objects.get(idtip_racun=1)
            valuta = Valuta.objects.get(idval=1)
            account = Racun.objects.create(naziv="test", tip=racun_tip, stanje=5000, idval=valuta, kime=self.provider)
            account.save()

            self.driver.get(f'{self.live_server_url}{reverse("account_list")}')
            delete_button = self.driver.find_element(By.CLASS_NAME, "deleteButton")
            delete_button.click()

            wait = WebDriverWait(self.driver, 5)
            confirm = wait.until(expected_conditions.alert_is_present())
            if test:
                confirm.accept()
                alert = wait.until(expected_conditions.alert_is_present())
                alert.accept()
                self.assertEqual(Racun.objects.filter(naziv="test").count(), 0)
            else:
                confirm.dismiss()
                self.assertEqual(Racun.objects.filter(naziv="test").count(), 1)


class TransactionTests(StaticLiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        firefox_options = Options()
        firefox_options.headless = True
        cls.driver = webdriver.Firefox(options=firefox_options,
                                       service=FirefoxService(executable_path=geckodriver_path))
        cls.driver.implicitly_wait(5)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()
        super().tearDownClass()

    def setUp(self):
        self.user = Korisnik.objects.create(kime="tester", lozinka="password", email="test@test.com")
        self.user.save()
        self.provider = RegKorisnik.objects.create(kime=self.user)
        self.provider.save()
        self.duser = User.objects.create_user(username=self.user.kime, email=self.user.email,
                                              password=self.user.lozinka)
        self.duser.save()

        self.driver.get(f'{self.live_server_url}{reverse("login")}')
        username = self.driver.find_element(By.NAME, "username")
        password = self.driver.find_element(By.NAME, "password")
        username.send_keys(self.user.kime)
        password.send_keys(self.user.lozinka)
        submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_button.click()
        wait = WebDriverWait(self.driver, 5)
        alert = wait.until(expected_conditions.alert_is_present())
        alert.accept()

        racun_tip = TipRacun.objects.get(idtip_racun=1)
        valuta = Valuta.objects.get(idval=1)
        self.account = Racun.objects.create(naziv="test", tip=racun_tip, stanje=10000, idval=valuta, kime=self.provider)
        self.account.save()
        self.kategorija = Kategorija.objects.create(naziv="testkat")

    def tearDown(self):
        transactions = Transakcija.objects.all()
        for transaction in transactions:
            transaction.delete()
        self.kategorija.delete()
        accounts = Racun.objects.all()
        for account in accounts:
            account.delete()
        self.provider.delete()
        self.user.delete()
        self.duser.delete()


    def test_delete_transaction(self):
        tests = [True, False]

        for test in tests:
            if test:
                kat = Kategorija.objects.create(naziv="test_category")
            else:
                kat = Kategorija.objects.get(naziv="test_category")
            tip = TipTransakcija.objects.get(idtip_transakcija=1)
            val = Valuta.objects.get(idval=1)
            tran = Transakcija.objects.create(naziv="testTran", idkat=kat, iznos=5000, datum="2025-10-27", tip=tip, racna=self.account, idval=val)
            tran.save()

            self.driver.get(f'{self.live_server_url}{reverse("transaction_list", args=[1])}')
            delete_button = self.driver.find_element(By.CLASS_NAME, "deleteButton")
            delete_button.click()

            wait = WebDriverWait(self.driver, 5)
            confirm = wait.until(expected_conditions.alert_is_present())
            if test:
                confirm.accept()
                alert = wait.until(expected_conditions.alert_is_present())
                alert.accept()
                self.assertEqual(Transakcija.objects.filter(naziv="testTran").count(), 0)
            else:
                confirm.dismiss()
                self.assertEqual(Transakcija.objects.filter(naziv="testTran").count(), 1)


    def test_edit_transaction(self):

        kat = Kategorija.objects.get(naziv="test_category")
        tip = TipTransakcija.objects.get(idtip_transakcija=1)
        val = Valuta.objects.get(idval=1)
        tran = Transakcija.objects.create(naziv="testTran", idkat=kat, iznos=5000, datum="2025-10-27", tip=tip,
                                          racna=self.account, idval=val)
        tran.save()

        self.driver.get(f'{self.live_server_url}{reverse("transaction_list", args=[1])}')
        edit_button = self.driver.find_element(By.CLASS_NAME, "editButton")
        edit_button.click()
        wait = WebDriverWait(self.driver, 5)

        iznos_input = self.driver.find_element(By.NAME, "iznos")
        iznos_input.clear()
        iznos_input.send_keys(150)
        self.driver.implicitly_wait(5)
        submit_button = self.driver.find_element(By.CLASS_NAME, "addButton")
        submit_button.click()

        wait = WebDriverWait(self.driver, 5)
        alert = wait.until(expected_conditions.alert_is_present())
        alert.accept()

        wait.until(expected_conditions.url_contains(reverse("transaction_list", args=[1])))
        self.assertIn("/transactions", self.driver.current_url)
        self.driver.implicitly_wait(5)
        self.assertEqual(Transakcija.objects.get(naziv="testTran").iznos, 150)

        edit_button = self.driver.find_element(By.CLASS_NAME, "editButton")
        edit_button.click()
        wait = WebDriverWait(self.driver, 5)

        val_input = self.driver.find_element(By.NAME, "idval")
        select = Select(val_input)
        select.select_by_index(2)

        submit_button = self.driver.find_element(By.CLASS_NAME, "addButton")
        submit_button.click()

        wait = WebDriverWait(self.driver, 5)
        alert = wait.until(expected_conditions.alert_is_present())
        alert.accept()

        wait.until(expected_conditions.url_contains(reverse("transaction_list", args=[1])))
        self.assertIn("/transactions", self.driver.current_url)
        self.driver.implicitly_wait(5)

        self.assertEqual(Transakcija.objects.get(naziv="testTran").idval, Valuta.objects.get(naziv="USD"))

class PretplataTest(StaticLiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        firefox_options = Options()
        firefox_options.headless = True
        cls.driver = webdriver.Firefox(options=firefox_options,
                                       service=FirefoxService(executable_path=geckodriver_path))
        cls.driver.implicitly_wait(5)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()
        super().tearDownClass()

    def setUp(self):
        self.user = Korisnik.objects.create(kime="tester", lozinka="password", email="test@test.com")
        self.user.save()
        self.provider = RegKorisnik.objects.create(kime=self.user)
        self.provider.save()
        self.duser = User.objects.create_user(username=self.user.kime, email=self.user.email,
                                              password=self.user.lozinka)
        self.duser.save()

        self.driver.get(f'{self.live_server_url}{reverse("login")}')
        username = self.driver.find_element(By.NAME, "username")
        password = self.driver.find_element(By.NAME, "password")
        username.send_keys(self.user.kime)
        password.send_keys(self.user.lozinka)
        submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_button.click()
        wait = WebDriverWait(self.driver, 5)
        alert = wait.until(expected_conditions.alert_is_present())
        alert.accept()

    def tearDown(self):
        debts = Dugovanje.objects.all()
        for debt in debts:
            debt.delete()
        subs = Pretplata.objects.all()
        for sub in subs:
            sub.delete()
        services = Usluga.objects.all()
        for service in services:
            service.delete()
        self.provider.delete()
        self.user.delete()
        self.duser.delete()

    def test_add_subscription(self):
        tests = [
            {
                "success": True,
                "duplicate": False,
                "naziv": "tester",
                "cena": 5000,
                "puta": 1,
                "period": 1,
                "datum": "2025-10-27"
            },
            {
                "success": True,
                "duplicate": True,
                "naziv": "tester",
                "cena": 3000,
                "puta": 1,
                "period": 1,
                "datum": "2025-10-27"
            },
            {
                "success": False,
                "duplicate": False,
                "naziv": "tester2",
                "cena": 0,
                "puta": 1,
                "period": 1,
                "datum": "2025-10-27"
            },
            {
                "success": False,
                "duplicate": False,
                "naziv": "tester3",
                "cena": 5000,
                "puta": 0,
                "period": 1,
                "datum": "2025-10-27"
            },
        ]

        for test in tests:
            self.driver.get(f'{self.live_server_url}{reverse("new_subscription")}')

            names_input = self.driver.find_element(By.NAME, "naziv")
            price_input = self.driver.find_element(By.NAME, "cena")
            times_input = self.driver.find_element(By.NAME, "puta")
            period_input = self.driver.find_element(By.NAME, "period")
            date_input = self.driver.find_element(By.NAME, "start_date")

            select = Select(period_input)

            names_input.send_keys(test["naziv"])
            price_input.send_keys(test["cena"])
            times_input.send_keys(test["puta"])
            select.select_by_index(test["period"])
            date_input.send_keys(test["datum"])

            submit_button = self.driver.find_element(By.CLASS_NAME, "addButton")
            submit_button.click()

            wait = WebDriverWait(self.driver, 5)

            try:
                alert = wait.until(expected_conditions.alert_is_present())
                alert.accept()
            except TimeoutException:
                self.assertFalse(test["success"])
                name_vm = names_input.get_attribute("validationMessage")
                price_vm = price_input.get_attribute("validationMessage")
                period_vm = period_input.get_attribute("validationMessage")
                date_vm = date_input.get_attribute("validationMessage")
                times_vm = times_input.get_attribute("validationMessage")

                self.assertTrue(any([name_vm, price_vm, period_vm, date_vm, times_vm]))

            if test["success"]:
                wait.until(expected_conditions.url_contains(reverse("subscription_list")))
                self.assertIn("/subscriptions", self.driver.current_url)
                self.assertGreater(Usluga.objects.filter(naziv=test["naziv"]).count(), 0)
            elif test["duplicate"]:
                self.assertEqual(Usluga.objects.filter(naziv=test["naziv"]).count(), 1)

    def test_delete_subscription(self):
        tests = [True, False]
        for test in tests:
            subs = Usluga.objects.create(naziv="test", cena=4000,puta=2,period=1, kime=self.provider.kime)
            subs.save()


            self.driver.get(f'{self.live_server_url}{reverse("subscription_list")}')
            delete_button = self.driver.find_element(By.CLASS_NAME, "deleteButton")
            delete_button.click()

            wait = WebDriverWait(self.driver, 5)
            confirm = wait.until(expected_conditions.alert_is_present())
            if test:
                confirm.accept()
                alert = wait.until(expected_conditions.alert_is_present())
                alert.accept()
                self.assertEqual(Usluga.objects.filter(naziv="test").count(), 0)
            else:
                confirm.dismiss()
                self.assertEqual(Usluga.objects.filter(naziv="test").count(), 1)

    def test_unsub(self):
        tests = [True, False]
        for test in tests:
            if Usluga.objects.filter(naziv="test").count() == 0:
                subs = Usluga.objects.create(naziv="test", cena=4000, puta=2, period=1, kime=self.provider.kime)
            else:
                subs = Usluga.objects.get(naziv="test")
            subs.save()

            self.driver.get(f'{self.live_server_url}{reverse("subscription_list")}')
            subButton = self.driver.find_elements(By.CLASS_NAME, "subButton")

            if test:
                subButton[0].click()
            else:
                subButton[1].click()

            wait = WebDriverWait(self.driver, 5)
            confirm = wait.until(expected_conditions.alert_is_present())
            if test:
                confirm.accept()
                alert = wait.until(expected_conditions.alert_is_present())
                alert.accept()
                self.assertEqual(Pretplata.objects.filter(idusl=subs.idusl, cena=4000).count(), 1)
                sub = Pretplata.objects.get(idusl=subs.idusl)
                self.assertEqual(Dugovanje.objects.filter(idpre=sub.idpre).count(), 1)
            else:
                confirm.accept()
                wait = WebDriverWait(self.driver, 5)
                alert = wait.until(expected_conditions.alert_is_present())
                alert.accept()
                self.assertEqual(Pretplata.objects.filter(idusl=subs.idusl, cena=4000).count(), 0)