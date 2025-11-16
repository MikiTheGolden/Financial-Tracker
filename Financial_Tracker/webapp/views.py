# Authors:
# Aleksandar Trajković 0071/2022
# Mihajlo Urošević 0244/2022
from datetime import date
from dateutil.relativedelta import relativedelta
from functools import wraps

from django.contrib.auth import logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect
from django.views.decorators.http import require_GET, require_POST

from .forms import AccountForm, TransactionForm, ReportForm, UserServiceForm, TransactionFilterForm, RegisterForm, \
    PaymentConfirmationForm, PaymentConfirmationFilterForm, BudgetForm, ProviderForm, ProviderServiceForm
from .models import *

DUMMY_USER_TOKEN = "123abc"
DEFAULT_PAGE = '/login'

def get_reg_user(kime: str):
    try:
        user = Korisnik.objects.get(kime=kime)
        return RegKorisnik.objects.get(kime=user)
    except (Korisnik.DoesNotExist, RegKorisnik.DoesNotExist):
        return None

def get_prov_user(kime: str):
    try:
        user = Korisnik.objects.get(kime=kime)
        return PruzalacUsluga.objects.get(kime=user)
    except (Korisnik.DoesNotExist, PruzalacUsluga.DoesNotExist):
        return None

def check_session(get_user_fun):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if request.user.is_authenticated:
                user = get_user_fun(request.user.username)
                if user is None:
                    #logout(request)
                    return redirect(DEFAULT_PAGE)
                return view_func(request, user, *args, **kwargs)
            else:
                return redirect(DEFAULT_PAGE)
        return wrapper
    return decorator

@require_GET
@check_session(get_reg_user)
def account_list(request, user):
    """
    View used to display all accounts of a registered user.

    A registered user needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page.

    + **Template**: :template:`registered_user_accounts.html`
    + **Context**:
        + *accounts* - a list of Racun objects, consisiting of only the user's accounts
    + **Author**: Aleksandar Trajković 0071/2022
    """

    accounts = Racun.objects.filter(kime=user)
    context = {
        'accounts': accounts,
    }
    return render(request, "registered_user_accounts.html", context)

@require_GET
@check_session(get_reg_user)
def budget_list(request, user):
    """
    View used to display all budgets of a registered user.

    A registered user needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page.

    + **Template**: :template:`registered_user_budgets.html`
    + **Context**:
        + *budgets* - a list of Budzet objects, consisiting of only the user's budgets
    + **Author**: Mihajlo Urošević 0244/2022
    """

    budgets = Budzet.objects.filter(kime=user)
    context = {
        'budgets': budgets,
    }
    return render(request, "registered_user_budgets.html", context)



@require_GET
def register_provider(requset):

    """
    View used to register a new provider. If the user is already logged in he will be redirected to the main page.
    A registered user will be redirected to the accounts page and a provider to the services page.
    If the provider being registered already exists the user will be notified.
    The name and username of the provider have to be unique.
    If the registration is successful the user will be redirected to the login page.

    + **Template**: :template:`provider_registration.html`
    + **Context**:
        + *form* - a ProviderForm used to register the provider
    + **Author**: Mihajlo Urošević 0244/2022
    """

    form = ProviderForm()
    context = {
        'form': form,
    }
    return  render(requset, "provider_registration.html", context)

@require_GET
@check_session(get_reg_user)
def new_budget(request, user):

    """
    View used to create a new budget for a registered user.
    A registered user needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page.

    + **Template**: :template:`registered_user_add_budgets.html`
    + **Context**:
        + *form* - BudgetForm used to create a new budget
    + **Author**: Mihajlo Urošević 0244/2022
    """

    form = BudgetForm(user)
    context = {
        'form': form,
    }
    return render(request, "registered_user_add_budgets.html", context)
@require_GET
def register(request):

    """
    View used to register a new user. If the user is already logged in he will be redirected to the main page.
    A registered user will be redirected to the accounts page and a provider to the services page.
    If the user being registered already exists the user will be notified.
    If the registration is successful the user will be redirected to the login page.

    **Template**: :template:`user_register.html`
    + **Context**:
        + *form* - RegisterForm used to register the user
    + **Author**: Mihajlo Urošević 0244/2022
    """

    if request.user.is_authenticated:
        return redirect("/accounts")
    else:
        form = RegisterForm()
        context = {
            'form': form,
        }
        return render(request, "user_registration.html", context)

@require_GET
def login(request):

    """
    View used to login a registered user. If the user is already logged in he will be redirected to the main page.
    A registered user will be redirected to the accounts page and a provider to the services page.
    The user has to be registered in order to log in. On a successful login he will be redirected to the main page.
    If the login fails the user is notified and remains on the login page

    **Template**: :template:`any_user_login_page.html`
    + **Context**:
        + *form* - AuthenticationForm used to log in
    + **Author**: Mihajlo Urošević 0244/2022
    """
    if request.user.is_authenticated:
        reguser = get_reg_user(request.user.username)
        provider = get_prov_user(request.user.username)
        if reguser is not None:
            return redirect("/accounts")
        elif provider is not None:
            return redirect("/services")
        else:
            logout(request)

    form = AuthenticationForm()
    context = {
        'form': form,
    }
    return render(request, "any_user_login_page.html", context)


@require_GET
@check_session(get_prov_user)
def services_view(requset, user):
    """
    View used to display all services of a provider.

    A user needs to be signed in as a provider to view this page.
    Otherwise the user will be redirected to the login page.

    + **Template**: :template:`provider_services.html`
    + **Context**:
        + *services* - a list of Usluga objects, consisiting of only the provider's services
    + **Author**: Mihajlo Urošević 0244/2022
    """
    services = Usluga.objects.filter(kime=user.kime)
    context = {
        'services': services,
    }

    return render(requset, "provider_services.html", context)

@require_GET
@check_session(get_reg_user)
def new_account(request, user):
    """
    View used to an account creation form

    A registered user needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page. The user needs to fill the account name and
    type, whilst the rest of the fields have default values. The name of the account
    needs to be unique on a per-account basis. If the user properly filled everything in
    and clicked the button for creating a new account, they will be informed that the
    account was created and redirected to the accounts page. Otherwise, they will be
    informed of the error they made in filling in the fields.

    + **Template**: :template:`registered_user_add_account.html`
    + **Context**:
        + *form* - an AccountForm used to create a Racun object
    + **Author**: Aleksandar Trajković 0071/2022
    """
    form = AccountForm()
    context = {
        'form': form,
    }
    return render(request, 'registered_user_add_account.html', context)


@require_GET
@check_session(get_reg_user)
def transaction_list(request, user, page):
    """
    View used to display a user's transactions

    A registered user needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page. The transactions are displayed in a paged
    manner, only showing 20 transactions per page. The user can go to the next page,
    the previous page or an arbitrary page if they exist. The user can also filter
    transactions by the transaction name, amount, and type.

    + **Template**: :template:`registered_user_transactions.html`
    + **Parameters**:
        + *page* - the page number, used to segregate the transactions into groups of 20
    + **Context**:
        + *transactions* - a list of Transakcija objects belonging to the user, alongside with the paging information
        + *filter_form* - a TransactionFilterForm used to filter the transactions
    + **Author**: Aleksandar Trajković 0071/2022
    """

    filter_form = TransactionFilterForm(request.GET)
    transactions = Transakcija.objects.filter(
        (Q(racsa__isnull=False) & Q(racsa__kime=request.user.username)) |
        (Q(racna__isnull=False) & Q(racna__kime=request.user.username))
    )

    if filter_form.is_valid():
        name = filter_form.cleaned_data['name']
        amount_from = filter_form.cleaned_data['amount_from']
        amount_to = filter_form.cleaned_data['amount_to']
        transaction_type = filter_form.cleaned_data['transaction_type']
        transactions = transactions.filter(naziv__icontains=name)
        if amount_from:
            transactions = transactions.filter(iznos__gte=amount_from)
        if amount_to:
            transactions = transactions.filter(iznos__lte=amount_to)
        if transaction_type:
            transactions = transactions.filter(tip=transaction_type)

    transactions = transactions.order_by('-idtra')
    paginator = Paginator(transactions, 20)
    context = {
        'transactions': paginator.get_page(page),
        "filter_form": filter_form,
    }
    return render(request, "registered_user_transactions.html", context)

@require_GET
@check_session(get_reg_user)
def new_transaction(request, user):
    """
    View used to display a transaction creation form used for creating a transaction

    A registered user needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page. The user has to fill all the fields. Based
    on the choice of transaction type, either the field for the *from account*,
    *to account* or both will be displayed and only the displayed filter is required.
    If a user has not started filling in any fields, and they type in the name of a
    transaction previously made by them, the rest of the fields will be filled with
    the values of the last transaction with that name. If the user properly filled
    everything in and clicked the button for creating a new transaction, they will be
    informed that the transaction was created and redirected to the transactions page.
    Otherwise, they will be informed of the error they made in filling in the fields.

    + **Template**: :template:`registered_user_transactions.html`
    + **Context**:
        + *form* - a TransactionForm used to create a Transakcija object
        + *types_map* - a dictionary of valid transaction types, used to pass that information to the js script
        + *edit* - bool inidcating the user is creating a new transaction and not editing an existing one
    + **Author**: Aleksandar Trajković 0071/2022
    """
    form = TransactionForm(user)
    types = TipTransakcija.objects.all()
    types_map = {t.naziv.lower(): t.idtip_transakcija for t in types}
    context = {
        'form': form,
        'types_map': types_map,
        'edit': False,
    }
    return render(request, 'registered_user_add_transaction.html', context)

@require_GET
@check_session(get_reg_user)
def edit_transaction(request, user, id):
    """
    View used to display a transaction creation form used for editing a transaction

    A registered user needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page. All the fields will be filled with the
    values from the Transakcija with *idtra*=*id*. All the fields need to be filled
    in before the user saves the changes, otherwise they will be informed of the
    error they made in filling in the fields. If they filled everything in properly,
    they will be informed that everything had been saved successfully.

    + **Template**: :template:`registered_user_transactions.html`
    + **Parameters**:
        + *id* - id of the Transakcija object
    + **Context**:
        + *form* - a TransactionForm used to edit a Transakcija object
        + *types_map* - a dictionary of valid transaction types, used to pass that information to the js script
        + *edit* - bool inidcating the user is eiditing an existing transaction instead of creating a new one
        + *id* - id of the Transakcija object
    + **Author**: Aleksandar Trajković 0071/2022
    """
    transaction = Transakcija.objects.get(idtra=id)
    form = TransactionForm(user, instance=transaction)
    types = TipTransakcija.objects.all()
    types_map = {t.naziv.lower(): t.idtip_transakcija for t in types}
    context = {
        'form': form,
        'types_map': types_map,
        'edit': True,
        'id': transaction.idtra
    }
    return render(request, 'registered_user_add_transaction.html', context)

@require_GET
@check_session(get_reg_user)
def transaction_report(request, user):
    """
    View used for generating a report of the user's transactions

    A registered user needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page. Only the period field needs to be filled in,
    all the others take the default value of all transactions. Based on the value of
    the period, the user will be provided with the field for a date, a month, a year
    or no field. If the user filled in all the fields properly, after they press the
    button for generating the report, a csv file will be downloaded. Otherwise, they
    will be informed of the error they made in filling in the fields.

    + **Template**: :template:`registered_user_report.html`
    + **Context**:
        + *form* - a ReportForm used to add filters to the transaction report
    + **Author**: Aleksandar Trajković 0071/2022
    """
    form = ReportForm(user)
    context = {
        'form': form,
    }
    return render(request, 'registered_user_report.html', context)

@require_GET
@check_session(get_reg_user)
def subscription_list(request, user):
    """
    View used for displaying a list of available services and user's subscriptions

    A registered user needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page. The user will be presented with the services
    they can subscribe to. They will also be presented with the services they have
    subscribed themselves to. They can also only display the services they have subscribed
    themselves to, by clicked the appropriate button above the table.

    + **Template**: :template:`registered_user_subscriptions.html`
    + **Context**:
        + *subscriptions* - a list of tuples, containing all services as the first element, and a subscription as the second if the user is subscribed to the service
    + **Author**: Aleksandar Trajković 0071/2022
    """
    provider_services = Usluga.objects.filter(kime__in=PruzalacUsluga.objects.all().values_list('kime', flat=True))
    my_services = Usluga.objects.filter(kime=user.kime)
    services = provider_services | my_services
    subscriptions = []
    for service in services:
        try:
            subscription = Pretplata.objects.filter(kime=request.user.username, idusl=service, cena__gte=0).get()
            unpaid = Dugovanje.objects.filter(idpre=subscription, idtra__isnull=True)
            unconfirmed = Dugovanje.objects.filter(idpre=subscription, idtra__isnull=False, poruka__isnull=True)
            recent = Dugovanje.objects.filter(idpre=subscription, idtra__isnull=False, datum__gt=date.today() - relativedelta(weeks=1))
            deadlines = unpaid | unconfirmed | recent
            if deadlines.count() == 0:
                subscriptions.append((service, subscription, None, True))
            else:
                for deadline in deadlines:
                    subscriptions.append((service, subscription, deadline, (unpaid.count() == 0 and unconfirmed.count() == 0) or subscription.idusl.user_defined))
        except Pretplata.DoesNotExist:
            subscriptions.append((service, None))
    return render(request, "registered_user_subscriptions.html", {'subscriptions': subscriptions})

@require_GET
@check_session(get_reg_user)
def new_subscription(request, user):
    """
    View used for displaying a user defined subscription creation form

    A registered user needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page. The user needs to fill in all the fields.
    After the user has filled everything in properly, they will be informed the
    subscription has been made. Alongside the subscription, an accompanying service and
    deadline will be made. Otherwise, they will be informed of the error they made
    in filling in the fields.

    + **Template**: :template:`registered_user_add_service.html`
    + **Context**:
        + *form* - a UserServiceForm used for creating a user defined subscription
        + *repetition_limits* - a list of lower and upper bounds for repetitions of a period, used to transfer the information to the js script
    + **Author**: Aleksandar Trajković 0071/2022
    """
    form = UserServiceForm()
    context = {
        'form': form,
        "repetition_limits": UserServiceForm.repetition_limits
    }
    return render(request, "registered_user_add_service.html", context)

@require_GET
@check_session(get_reg_user)
def payment_confirmation(request, user, id):
    """
    View used for displaying a subscription payment confirmation page

    A registered user needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page. The user doesn´t need to fill any fields in the filter form.
    If they do fill some field and press the filter button, all transactions which don´t fulfill the filter
    will be removed. The user can only use transactions which are owned by him, which have the same
    amount as the price of the subscription and that are of type "expense". The user has to select a
    transaction to confirm the payment. If the user filled in the field properly, after they press the
    button for confirming the payment, they will receive a message stating as such. Otherwise, they
    will be informed of the error they made in filling in the field.

    + **Template**: :template:`registered_user_confirm_payment.html`
    + **Context**:
        + *filter_form* - a PaymentConfirmationFilterForm used to filter the transactions
        + *form* - a PaymentConfirmationForm used for picking the transaction which confirms the payment
        + *deadline* - the deadline that is being confirmed
    + **Author**: Aleksandar Trajković 0071/2022
    """
    deadline = Dugovanje.objects.get(iddug=id)
    transactions = Transakcija.objects.filter(
            racsa__kime=user, iznos=deadline.cena, tip=TipTransakcija.objects.get(naziv__iexact="rashod")
        )

    filter_form = PaymentConfirmationFilterForm(user, request.GET)
    if filter_form.is_valid():
        name = filter_form.cleaned_data['name']
        category = filter_form.cleaned_data['category']
        date_from = filter_form.cleaned_data['date_from']
        date_to = filter_form.cleaned_data['date_to']
        account = filter_form.cleaned_data['account']

        transactions = transactions.filter(naziv__icontains=name)
        if category is not None:
            transactions = transactions.filter(idkat=category)
        if date_from is not None:
            transactions = transactions.filter(datum__gte=date_from)
        if date_to is not None:
            transactions = transactions.filter(datum__lte=date_to)
        if account is not None:
            transactions = transactions.filter(racsa=account)

    form = PaymentConfirmationForm(transactions)
    context = {
        'form': form,
        'filter_form': filter_form,
        'deadline': deadline,
    }
    return render(request, "registered_user_confirm_payment.html", context)



@require_GET
@check_session(get_prov_user)
def new_service(request, user):
    """
    View used for displaying a provider service creation form

    A provider needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page.
    After the service has been created, the user will be notified and redirected to the services
    page where they can view the services they have created


    + **template** :template:`registered_user_new_service.html`
    + **Context**:
        + *form* - a ProviderServiceForm used to create the service
    + **Author**: Mihajlo Urošević 0244/2022
    """

    form = ProviderServiceForm()
    context = {
        'form': form,
    }

    return render(request, "provider_add_service.html", context)


@require_GET
@check_session(get_prov_user)
def service_subs(request, user, id):
    """
    View used for displaying subscribers to a specific service

    A provider needs to be signed in to view this page, otherwise the visitor
    will be redirected to the login page.

    + **template** :template:`provider_subscriptions.html`
    + **Context**:
        + *subs* - List of subscribers to the service
        + *dugovi* - List of debts which exist for all the users subscribed to the service
        + *usluga* - The service which is being viewed
    + **Author**: Mihajlo Urošević 0244/2022
    """
    subs = Pretplata.objects.filter(idusl=id).exclude(cena=-1)


    dug = []
    for sub in subs:

        if Dugovanje.objects.filter(idpre=sub.idpre).exclude(poruka="").count() == 0:
            continue
        dug.append(Dugovanje.objects.filter(idpre=sub.idpre).exclude(poruka="").get())
        sub.dugovanja = Dugovanje.objects.filter(idpre=sub.idpre).exclude(poruka="").count()

    print(dug)
    context = {
        'subs': subs,
        'dugovi': dug,
        'usluga': Usluga.objects.get(idusl=id),
    }
    return render(request, 'provider_subscriptions.html', context)