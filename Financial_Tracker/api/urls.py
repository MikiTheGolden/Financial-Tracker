# Authors:
# Aleksandar Trajković 0071/2022
# Mihajlo Urošević 0244/2022

from django.contrib import admin
from django.contrib.auth.views import LoginView
from django.urls import path

from webapp.views import register_provider
from .category_autocomplete import CategoryAutocomplete
from .views import *

urlpatterns = [
    path('get-currencies', get_currencies),
    path('add_account', add_account, name='add_account'),
    path('delete_account', delete_account, name='delete_account'),
    path('add_transaction', add_transaction, name='add_transaction'),
    path('save_transaction/<int:id>', save_transaction, name='save_transaction'),
    path('delete_transaction', delete_transaction, name='delete_transaction'),
    path('generate_transaction_report', generate_transaction_report, name='generate_transaction_report'),
    path('get_currency_exchange', get_currency_exchange, name='get_currency_exchange'),
    path("category_autocomplete", CategoryAutocomplete.as_view(), name="category_autocomplete"),
    path("autofill_transaction", autofill_transaction, name='autofill_transaction'),
    path("add_user_service", add_user_service, name='add_user_service'),
    path('login', login_view, name="login_view"),
    path('logout', logout_view, name='logout_view'),
    path('confirm_subscription/<int:id>', confirm_payment, name='confirm_subscription'),
    path('unsubscribe/<int:id>', unsubscribe, name='unsubscribe'),
    path('subscribe/<int:id>', subscribe, name='subscribe'),
    path('delete_user_service/<int:id>', delete_user_service, name='delete_user_service'),
    path('register', register, name='register_api'),
    path('delete_budget', delete_budget, name='delete_budget'),
    path('add_budget', add_budget, name='add_budget'),
    path('add_provider_service', add_provider_service, name='add_provider_service'),
    path('register_provider', register_provider_view, name='register_provider_api'),
    path('delete_service', delete_service, name='delete_service'),
    path('subscription_confirm', subscription_confirm, name='subscription_confirm'),
    path('subscription_deny', subscription_deny, name='subscription_deny'),
    path('subscription_notify', subscription_notify, name='subscription_notify'),
]