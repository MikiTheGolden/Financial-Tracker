# Authors:
# Aleksandar Trajković 0071/2022
# Mihajlo Urošević 0244/2022

from datetime import datetime, date
import json
from functools import wraps

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.db.models import Q
from django.db.models import Q, Max

from django.http import JsonResponse
from django.shortcuts import redirect
from django.views.decorators.http import require_GET, require_POST, require_http_methods
from rest_framework.authtoken.models import Token

from webapp.forms import *
from webapp.models import *
from webapp.views import DEFAULT_PAGE, check_session, get_reg_user, get_prov_user
from api.models import *

def is_date(string):
    try:
        datetime.strptime(string, "%d.%m.%Y")
        return True
    except ValueError:
        return False

# Returns true if the param is valid otherwise false
# Always checks that the parameter is not empty
# If require_number is set to True, checks if the param is a number
# If require_date is set to True, checks if the param is a date in the format dd.MM.yyyy
# If require_unique is set to True, checks that the param is not currently present in the table
# If require_present is set to True, checks that the param is currently present in the table
# require_unique and require_present cannot both be set to True at the same time
# If require_unique or require_present are True, a table must be provided
# If table_column is provided, it is checked for uniqueness/presence, otherwise the primary key is checked
def check_param(param, table = None,
                table_column = None,
                require_number = False,
                require_date = False,
                require_unique = False,
                require_present = False):
    if param in [None, '', []] or (param is str and param.strip() == ""):
        return False
    if require_number and not param.isnumeric():
        return False
    if require_date and not is_date(param):
        return False

    if require_present and table is not None:
        if table_column is not None:
            if table.objects.filter(**{table_column: param}).count() == 0:
                return False
        elif table.objects.filter(pk=param).count() == 0:
            return False

    if require_unique and table is not None:
        if table_column is not None:
            if table.objects.filter(**{table_column: param}).count() > 0:
                return False
        elif table.objects.filter(pk=param).count() == 0:
            return False

    return True

# Returns true if the param is valid otherwise false
# Works like check_param, but takes an arbitrary number of params
def check_params(table, require_present=False, require_unique=False, **kwargs):
    for key, value in kwargs.items():
        if (value in [None, '', []] or key in [None, '', []] or
                (value is str and value.strip() == "") or
                (key is str and key.strip() == "")):
            return False

    if require_present:
        for key, value in kwargs.items():
            if not table.objects.filter(**{key: value}).exists():
                return False

    if require_unique:
        if table.objects.filter(**kwargs).exists():
            return False

    return True

def get_error(form):
    """
    Function used for fetching the first error from a form
    + **Paramters**:
        + *form* - form from which the error needs to be fetched
    + **Returns**: the first error message of a form, or a default string if the form doens´t have an error for some reason
    + **Author**: Aleksandar Trajković 0071/2022
    """
    if len(form.errors) > 0:
        return next(iter(form.errors.values()))[0]
    else:
        return "Nepoznata greška"

def require_ajax(view_func):
    def wrapper(request, *args, **kwargs):
        if request.headers.get('x-requested-with') != 'XMLHttpRequest':
            return redirect(DEFAULT_PAGE)
        return view_func(request, *args, **kwargs)
    return wrapper

@require_GET
@require_ajax
def get_currencies(request):
    """
    API call used for fetching all currencies with an AJAX request

    The user needs to send this request with AJAX, otherwise they will be redirected
    to the login page.

    + **Returns**: a list of all currencies, with their ids and 3 letter representation
    + **Author**: Aleksandar Trajković 0071/2022
    """
    currencies = Valuta.objects.all()
    data = [{"id": c.idval, "naziv": c.naziv} for c in currencies]
    return JsonResponse(data, safe=False)

@require_POST
@check_session(get_reg_user)
@require_ajax
def add_account(request, user):
    """
    API call used for adding an account

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page.

    + **Parameters**: all the fields of an AccountForm
    + **Returns**: If there is an error in the form, the error message, otherwise the newly created account's id
    + **Author**: Aleksandar Trajković 0071/2022
    """

    form = AccountForm(request.POST)
    form.instance.kime = user
    if form.is_valid():
        account = form.save()
        return JsonResponse({"id": account.idrac}, status=200)
    else:
        return JsonResponse({"message": next(iter(form.errors.values()))[0]}, status=400)


@require_POST
@require_ajax
def register(request):

    """
    API call used for registering a new account

    The user needs to send this request with AJAX. If the user data satisfies the constraints the user will be registered

    + **Parameters**: all the fields of an RegisterForm
    + **Returns**: If there is an error in the form, the error message, otherwise the newly created account's username
    + **Author** Mihajlo Urošević 0244/2022
    """

    form = RegisterForm(request.POST)
    if form.is_valid():
        korisnik = form.save()
        regKor = RegKorisnik.objects.create(kime=korisnik)
        korisnik.save()
        user = User.objects.create_user(username=korisnik.kime, email=korisnik.email, password=korisnik.lozinka)
        user.save()
        return JsonResponse({"id": korisnik.kime}, status=200)
    else:
        error = next(iter(form.errors.values()))[0]
        return JsonResponse({"error": error}, status=400)

@require_http_methods(["DELETE"])
@check_session(get_reg_user)
@require_ajax
def delete_account(request, user):
    """
    API call used for deleting an account

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page. Alongside the deletion of the account, all the transactions
    associated with that account will be deleted or edited.

    + **Parameters**:
        + *id* - the id of the account to delete
    + **Returns**: If the account doesn't exist, an error message, otherwise the deleted account's id
    + **Author**: Aleksandar Trajković 0071/2022
    """

    try:
        data = json.loads(request.body)
        id = data.get("id")
        account = Racun.objects.get(idrac=id)
        if account.kime != user:
            return JsonResponse({"message": "Dati račun ne pripada Vama."}, status=400)
        for transaction in Transakcija.objects.filter(Q(racsa=account) | Q(racna=account)):
            transaction.mutate(account)
        account.delete()
        return JsonResponse({"id": account.idrac}, status=200)
    except Exception as e:
        return JsonResponse({"message": "Dati račun ne postoji."}, status=400)


@require_POST
@check_session(get_reg_user)
@require_ajax
def add_budget(request, user):

    """
    API call used for creating a budget

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page.

    + **Parameters**: all the fields of an BudgetForm
    + **Returns**: If there is an error in the form, the error message, otherwise the newly created budgets's id
    + **Author**: Mihajlo Urošević 0244/2022
    """

    form = BudgetForm(user, request.POST)
    form.instance.kime = user

    if form.is_valid():
        budget = form.save()
        budget.stanje = 0
        budget.save()
        return JsonResponse({"id": budget.idbud}, status=200)
    else:
        return JsonResponse({"message": next(iter(form.errors.values()))[0]}, status=400)


@require_http_methods(["DELETE"])
@check_session(get_reg_user)
@require_ajax
def delete_budget(request, user):
    """
    API call used for deleting a budget

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page.

    + **Parameters**:
        + *id* - the id of the budget to delete
    + **Returns**: If the budget doesn't exist, an error message, otherwise the deleted budget's id
    + **Author**: Mihajlo Urošević 0244/2022
    """

    try:
        data = json.loads(request.body)
        id = data.get("id")
        budget = Budzet.objects.get(idbud=id)
        if budget.kime != user:
            return JsonResponse({"message" : "Dati budžet ne pripada Vama."}, status=400)
        budget.delete()
        return JsonResponse({"id": budget.idbud}, status=200)
    except Exception as e:
        return JsonResponse({"message" : "Dati budžet ne postoji."}, status=400)

@require_POST
@require_ajax
def login_view(request):

    """
    API call used for logging in

    The user needs to send this request with AJAX. If the user data satisfies the constraints the user will be logged in.
    Otherwise, an error message will be returned

    + **Parameters**: all the fields of an AuthenticationForm
    + **Returns**: If there is an error in the form, the error message, otherwise the token and username
    + **Author** Mihajlo Urošević 0244/2022

    """

    if request.method == "POST":
        form = AuthenticationForm(request)
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(username=username, password=password)
        if user is not None:
            token, created = Token.objects.get_or_create(user=user)
            login(request, user)
            provider = get_prov_user(user.username)
            korisnik = Korisnik.objects.get(kime=user.username)
            if korisnik.lozinka != password:
                korisnik.lozinka = password
                korisnik.save()
            is_provider = False
            if provider is not None:
                is_provider = True
            return JsonResponse({
                "token": token.key,
                "username": user.username,
                "is_provider": is_provider,
            })
        else:
            return JsonResponse({
                'error': "Korisničko ime ili lozinka su nerpavilni."
            }, status=401)
    return JsonResponse( {'error' : 'Nevalidan zahtev. '}, status=405)

@require_GET
@require_ajax
def logout_view(request):

    """
    API call used for logging out

    The user needs to  be logged in in order to log out. When successful the user will be logged out and redirects to the login page.
    + **Returns**: If there is an error, the error message, otherwise a success message
    + **Author** Mihajlo Urošević 0244/2022
    """
    if request.user.is_authenticated:
        logout(request)
        return JsonResponse({"message": "Izlogovan"}, status=200)
    else:
        return JsonResponse({"message": "Morate biti ulogovani da se izlobujete."}, status=403)

@require_GET
@require_ajax
def get_currency_exchange(request):
    """
    API call used for currency exchange

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page.

    + **Parameters**:
        + *from* - the id of the currency from which the exchange is being done
        + *to* - the id of the currency to which the exchange is being done
        + *amount* - the amount of the currency from which the exchange is being done
        + *date* - the date for which to take the exchange rate
    + **Returns**: If there is an error in the currency convertion, an error, otherwise the convereted amount
    + **Author**: Aleksandar Trajković 0071/2022
    """

    from_cur = request.GET.get("from")
    to_cur = request.GET.get("to")
    amount = request.GET.get("amount")
    date = request.GET.get("date")

    if not check_param(from_cur, Valuta, require_number=True, require_present=True):
        return JsonResponse({"message": 'Nevalidna valuta "Iz".'}, status=400)
    if not check_param(to_cur, Valuta, require_number=True, require_present=True):
        return JsonResponse({"message": 'Nevalidna valuta "U".'}, status=400)
    if not check_param(amount, require_number=True):
        return JsonResponse({"message": 'Nevalidan količina.'}, status=400)
    if not check_param(date, require_date=True):
        return JsonResponse({"message": 'Nevalidan datum.'}, status=400)

    cc = CurrencyConvertor()
    result = cc.convert(from_cur, to_cur, amount, date)
    if result is None:
        return JsonResponse({"message": 'Nije bilo moguće dohvatiti kurs'}, status=400)
    return JsonResponse({"result": result}, status=200)

@require_POST
@check_session(get_reg_user)
@require_ajax
def add_transaction(request, user):
    """
    API call used for adding a transaction

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page. Along with the transaction creation, the account's
    balance is also updated appropriately.

    + **Parameters**: all the fields of an TransactionForm
    + **Returns**: If there is an error in the form, the error message, otherwise the newly created transaction's id
    + **Author**: Aleksandar Trajković 0071/2022
    """

    form = TransactionForm(user, request.POST)
    if form.is_valid():
        transaction = form.save()
        transaction.update_balance()
        return JsonResponse({"id": transaction.idtra}, status=200)
    else:
        return JsonResponse({"message": next(iter(form.errors.values()))[0]}, status=400)

@require_POST
@check_session(get_reg_user)
@require_ajax
def save_transaction(request, user, id):
    """
    API call used for editing an existing transaction

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page. Along with the transaction editing, the account's
    balance is also updated appropriately.

    + **Parameters**:
        + all the fields of an TransactionForm
        + *id* - the id of the transaction
    + **Returns**: If there is an error in the form, the error message, otherwise the edited transaction's id
    + **Author**: Aleksandar Trajković 0071/2022
    """

    prev = Transakcija.objects.get(idtra=id)
    prev_balance = prev.iznos
    form = TransactionForm(user, request.POST, instance=prev)
    if form.is_valid():
        new = form.save()
        new.update_balance(prev_balance)
        return JsonResponse({"id": new.idtra}, status=200)
    else:
        return JsonResponse({"message": next(iter(form.errors.values()))[0]}, status=400)


@require_POST
@require_ajax
def register_provider_view(request):
    """
    API call used for registering a new provider

    The user needs to send this request with AJAX. If the user data satisfies the constraints the user will be registered

    + **Parameters**: all the fields of an ProviderForm
    + **Returns**: If there is an error in the form, the error message, otherwise the newly created account's username
    + **Author** Mihajlo Urošević 0244/2022
    """

    form = ProviderForm(request.POST)
    if form.is_valid():
        korisnik = form.save()
        provider = PruzalacUsluga.objects.create(kime=korisnik, naziv=form.cleaned_data['naziv'])
        provider.save()
        user = User.objects.create_user(username=korisnik.kime, email=korisnik.email, password=korisnik.lozinka)
        user.save()
        return JsonResponse({"id": korisnik.kime}, status=200)
    else:
        error = next(iter(form.errors.values()))[0]
        return JsonResponse({"error": error}, status=400)


@require_http_methods(["DELETE"])
@check_session(get_reg_user)
@require_ajax
def delete_transaction(request, user):
    """
    API call used for deleting an existing transaction

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page. Along with the transaction deletion, the account's
    balance is also updated appropriately.

    + **Parameters**:
        + *id* - the id of the transaction
    + **Returns**: If there is an error, the error message, otherwise the deleted transaction's id
    + **Author**: Aleksandar Trajković 0071/2022
    """
    try:
        data = json.loads(request.body)
        id = data.get("id")
        transaction = Transakcija.objects.get(idtra=id)

        if transaction.get_user() != user:
            return JsonResponse({"message": "Data transakcija ne pripada Vama."}, status=400)
        prev = transaction.iznos
        transaction.iznos = 0
        transaction.update_balance(prev)
        transaction.delete()
        return JsonResponse({"id": transaction.idtra}, status=200)
    except Exception as e:
        return JsonResponse({"message": "Data transakcija ne postoji."}, status=400)

@require_POST
@check_session(get_reg_user)
@require_ajax
def generate_transaction_report(request, user):
    """
    API call used for creating a transaction report

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page.

    + **Parameters**:
        + *period* - the period option for the report
            + *date* - if the period is ReportGenerator.DAY, the date for the report
            + *month* - if the period is ReportGenerator.MONTH, the month for the report
            + *year* - if the period is ReportGenerator.YEAR, the year for the report
        + *category* - the category for filtering transactions
        + *type* - the transaction type for filtering transactions
        + *currency* - the currency for filtering transactions
        + *amount* - the amount for filtering transactions
    + **Returns**: If there is an error, the error message, otherwise the csv file of the report
    + **Author**: Aleksandar Trajković 0071/2022
    """
    form = ReportForm(user, request.POST)
    if form.is_valid():
        rg = ReportGenerator(request, user)
        return rg.getResponse()
    else:
        return JsonResponse({"message": get_error(form)}, status=400)

@require_GET
@check_session(get_reg_user)
@require_ajax
def autofill_transaction(request, user):
    """
    API call used for autofilling fielding in a TransactionForm

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page.

    + **Parameters**:
        + *name* - the name the user inputted so far
    + **Returns**: If no transaction matches the name, nothing, otherwise the field's of the last transaction with that name
    + **Author**: Aleksandar Trajković 0071/2022
    """
    name = request.GET.get("name")
    transactions = Transakcija.objects.filter(naziv__iexact=name)
    if not transactions.exists():
        return JsonResponse({}, status=404)

    transaction = transactions.order_by("-idtra").first()
    return JsonResponse({
        "category": {
            "id": transaction.idkat.idkat,
            "name": transaction.idkat.naziv
        },
        "amount": transaction.iznos,
        "currency": transaction.idval.idval,
        "type": transaction.tip.idtip_transakcija,
        "accountFrom": transaction.racsa.idrac if transaction.racsa else None,
        "accountTo": transaction.racna.idrac if transaction.racna else None,
    }, status=200)

@require_POST
@check_session(get_reg_user)
@require_ajax
def add_user_service(request, user):
    """
    API call used for creating a user defined subscription

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page. Alongside the subscription, an accompanying
    service and deadline for payment is also made.

    + **Parameters**: all the fields of a UserServiceForm
    + **Returns**: If there is an error in the form, the error message, otherwise the newly created subscription's id
    + **Author**: Aleksandar Trajković 0071/2022
    """
    form = UserServiceForm(request.POST)
    form.instance.kime = user.kime
    if form.is_valid():
        service = form.save()
        subscription = Pretplata.objects.create(kime=user, idusl=service, cena=service.cena, datum=form.cleaned_data["start_date"])
        due = Dugovanje.objects.create(
            idpre=subscription,
            datum=form.cleaned_data["start_date"],
            cena=service.cena,
            rbr=subscription.next_num()
        )
        return JsonResponse({"id": subscription.idpre}, status=200)
    else:
        return JsonResponse({"message": get_error(form)}, status=400)

@require_POST
@check_session(get_reg_user)
@require_ajax
def confirm_payment(request, user, id):
    """
    API call used for confirming a payment for a user's subscription

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page.

    + **Parameters**: all the fields of a PaymentConfirmationForm
    + **Returns**: If there is an error in the form, the error message, otherwise the due deadline's id
    + **Author**: Aleksandar Trajković 0071/2022
    """
    deadline = Dugovanje.objects.get(iddug=id)
    if deadline.idpre.kime != user:
        return JsonResponse({"message": "Ovo dugovanje ne pripada Vama. Zašto plaćate tuđe račune?"}, status=400)

    transactions = Transakcija.objects.filter(
        racsa__kime=user, iznos=deadline.cena, tip=TipTransakcija.objects.get(naziv__iexact="rashod")
    )
    form = PaymentConfirmationForm(transactions, request.POST)
    if form.is_valid():
        deadline.idtra = form.cleaned_data["transaction"]
        deadline.poruka = None
        deadline.save()
        return JsonResponse({"id": id}, status=200)
    else:
        return JsonResponse({"message": get_error(form)}, status=400)

@require_POST
@check_session(get_reg_user)
@require_ajax
def unsubscribe(request, user, id):
    """
    API call used for unsubscribing a user from a subscription

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page. The user also needs to have an active subscription to be
    able to actually unsubscribe. They also need to have fulfilled all deadlines for the subscription.

    + **Returns**: If there is an error, the error message, otherwise the subscription's id
    + **Author**: Aleksandar Trajković 0071/2022
    """
    service = Usluga.objects.get(idusl=id)
    if service is None:
        return JsonResponse({"message": "Data usluga ne postoji."}, status=400)

    subscription = Pretplata.objects.filter(kime=user, idusl=service, cena__gte=0)
    if subscription.count() == 0:
        return JsonResponse({"message": "Niste pretplaćeni na datu uslugu."}, status=400)

    subscription = subscription.first()
    deadlines = Dugovanje.objects.filter(idpre=subscription).exclude(poruka="")
    if deadlines.count() != 0 and not service.user_defined:
        return JsonResponse({"message": "Ne možete se odjaviti sa pretplate dok ne izmirite sve dugove ka njoj."}, status=400)

    subscription.cena = -1
    subscription.save()
    return JsonResponse({"id": subscription.idpre}, status=200)

@require_POST
@check_session(get_reg_user)
@require_ajax
def subscribe(request, user, id):
    """
    API call used for subscribing a user to a service

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page. The user cannot have an active subscription to be
    able to actually subscribe.

    + **Returns**: If there is an error, the error message, otherwise the subscription's id
    + **Author**: Aleksandar Trajković 0071/2022
    """
    service = Usluga.objects.get(idusl=id)
    if service is None:
        return JsonResponse({"message": "Data usluga ne postoji."}, status=400)

    subscription = Pretplata.objects.filter(kime=user, idusl=service, cena__gte=0)
    if subscription.count() != 0:
        return JsonResponse({"message": "Već ste pretplaćeni na datu uslugu."}, status=400)

    subscription = Pretplata.objects.create(idusl=service, kime=user, datum=date.today(), cena=service.cena)
    Dugovanje.objects.create(idpre=subscription, rbr=subscription.next_num(), datum=subscription.datum, cena=service.cena)
    return JsonResponse({"id": subscription.idpre}, status=200)

@require_http_methods(["DELETE"])
@check_session(get_reg_user)
@require_ajax
def delete_user_service(request, user, id):
    """
    API call used for deleting a user-defined service

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page. The user needs to own the service to be able to delete it.

    + **Returns**: If there is an error, the error message, otherwise the service's id
    + **Author**: Aleksandar Trajković 0071/2022
    """

    service = Usluga.objects.get(idusl=id)
    if service is None:
        return JsonResponse({"message": "Data usluga ne postoji."}, status=400)
    if not service.user_defined:
        return JsonResponse({"message": "Nemate prava da izbrišete datu uslugu."}, status=403)
    if service.kime != user.kime:
        return JsonResponse({"message": "Nemate prava da izbrišete datu uslugu."}, status=403)

    for subscription in service.pretplata_set.all():
        for deadline in subscription.dugovanje_set.all():
            deadline.delete()
        subscription.delete()
    service.delete()
    return JsonResponse({"message": id}, status=200)


@require_POST
@check_session(get_prov_user)
@require_ajax
def add_provider_service(request, user):
    """
    API call used for adding a provider service

    The user needs to send this request with AJAX and signed in as a provider, otherwise they will
    be redirected to the login page.

    + **Parameters**: all fields in ProviderServiceForm
    + **Returns**: If there is an error, the error message, otherwise the service's id
    + **Author**: Mihajlo Urošević 0244/2022
    """
    form = ProviderServiceForm(request.POST)
    form.instance.kime = user.kime
    if form.is_valid():
        service = form.save()
        return JsonResponse({"id": service.idusl}, status=200)
    else:
        return JsonResponse({"message": get_error(form)}, status=400)


@require_http_methods(["DELETE"])
@check_session(get_prov_user)
@require_ajax
def delete_service(request, user):
    """
    API call used for deleting a service

    The user needs to send this request with AJAX and signed in as a provider, otherwise they will
    be redirected to the login page. Also, the user has to be logged in as a provider who is
    the owner of the service.

    + **Returns**: If there is an error, the error message, otherwise the service's id
    + **Author**: Mihajlo Urošević 0244/2022
    """

    try:
        data = json.loads(request.body)
        id = data.get("id")
        service = Usluga.objects.get(idusl=id)
        if service.kime != user.kime:
            return JsonResponse({'message': "Data usluga ne pripada vama."}, status=400)
        for pretplata in Pretplata.objects.filter(idusl=id):
            for dugovanje in Dugovanje.objects.filter(idpre=pretplata.idpre):
                dugovanje.delete()
            pretplata.delete()
        service.delete()
        return JsonResponse({"message": id}, status=200)
    except Exception as error:
        return JsonResponse({"message": "Data usluga ne postoji."}, status=400)

@require_http_methods(["PUT"])
@check_session(get_prov_user)
@require_ajax
def subscription_confirm(request, user):
    """
    API call used for confirming a subscription payment

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page. Also, the user has to be logged in as a provider who
    is the owner of the service.

    + **Parameters**:
        + *id*: id of the debt which is being confirmed as paid
    + **Returns**: If there is an error, the error message, otherwise the confirmed debt id
    + **Author**: Mihajlo Urošević 0244/2022
    """

    try:
        data = json.loads(request.body)
        id = data.get("id")
        debt = Dugovanje.objects.get(iddug=id)
        if debt.idpre.idusl.kime != user.kime:
            return JsonResponse({'message': "Data usluga ne pripada vama."}, status=400)
        debt.poruka = ""
        debt.save()
        return JsonResponse({"message": id}, status=200)
    except Exception as error:
        return JsonResponse({"message": "Dato dugovanje ne postoji."}, status=400)

@require_http_methods(["PUT"])
@check_session(get_prov_user)
@require_ajax
def subscription_deny(request, user):
    """
    API call used for denying a subscription payment

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page. Also, the user has to be logged in as a provider who
    is the owner of the service. The message the user provides will be sent to the user
    which is the one who subscribed

    + **Parameters**:
        + *id*: id of the debt which is being declined
        + *msg*: The message of the reason for denial which is sent to the user
    + **Returns**: If there is an error, the error message, otherwise the denied debt id
    + **Author**: Mihajlo Urošević 0244/2022
    """

    try:
        data = json.loads(request.body)
        id = data.get("id")
        msg = data.get("msg")
        if not msg or str(msg).strip() == "":
            return JsonResponse({'message': "Poruka ne može da bude prazna."}, status=400)
        debt = Dugovanje.objects.get(iddug=id)
        if debt.idpre.idusl.kime != user.kime:
            return JsonResponse({'message': "Data usluga ne pripada vama."}, status=400)
        debt.idtra = None
        debt.poruka = msg
        debt.save()
        return JsonResponse({"message": id}, status=200)
    except Exception as error:
        return JsonResponse({"message": "Dato dugovanje ne postoji."}, status=400)


@require_http_methods(["PUT"])
@check_session(get_prov_user)
@require_ajax
def subscription_notify(request, user):
    """
    API call used for notifying a user about a due payment

    The user needs to send this request with AJAX and signed in, otherwise they will
    be redirected to the login page. Also, the user has to be logged in as a provider who
    is the owner of the service.

    + **Parameters**:
        + *id*: id of the debt for which the user will be notified about payment
    + **Returns**: If there is an error, the error message, otherwise the debt id
    + **Author**: Mihajlo Urošević 0244/2022
    """
    try:
        data = json.loads(request.body)
        id = data.get("id")
        debt = Dugovanje.objects.get(iddug=id)
        if debt.idpre.idusl.kime != user.kime:
            return JsonResponse({'message': "Data usluga ne pripada vama."}, status=400)
        debt.poruka = "Molimo Vas da izmirite svoja zaduženja"
        debt.save()
        return JsonResponse({"message": id}, status=200)
    except Exception as error:
        return JsonResponse({"message": "Dato dugovanje ne postoji."}, status=400)