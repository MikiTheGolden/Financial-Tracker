# Authors:
# Aleksandar Trajković 0071/2022
# Mihajlo Urošević 0244/2022

from django.contrib import admin
from django.urls import path, re_path
from .views import *
urlpatterns = [
    path('login', login, name="login"),
    path('accounts/new', new_account, name="new_account"),
    path('accounts', account_list, name='account_list'),
    path('transactions/<int:page>/', transaction_list, name='transaction_list'),
    path('transactions/new', new_transaction, name='new_transaction'),
    path('transactions/<int:id>/edit', edit_transaction, name='edit_transaction'),
    path('transactions/report', transaction_report, name='transaction_report'),
    path('subscriptions', subscription_list, name='subscription_list'),
    path("subscriptions/new", new_subscription, name='new_subscription'),
    path("subscriptions/confirm/<int:id>", payment_confirmation, name="payment_confirmation"),
    path('register', register, name='register'),
    path('budgets', budget_list, name='budgets_list'),
    path('budgets/new', new_budget, name='new_budget'),
    path('registerprovider', register_provider, name='register_provider'),
    path('services', services_view, name='services_list'),
    path('services/new', new_service, name='new_service'),
    path('services/<int:id>', service_subs, name='service_subs'),
    re_path(r'^', lambda request: redirect(DEFAULT_PAGE), name='default')
]
