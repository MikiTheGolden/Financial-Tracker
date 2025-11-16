from dal import autocomplete
from django import forms
from django.db.models import Q
from django.forms import ModelForm
from transaction import Transaction

from api.report_generator import ReportGenerator
from .models import *
from api.models import *

class AccountForm(ModelForm):
    """
    Model form for creating a new account for a registered user

    + **Fields**:
        + *naziv* - The name of the account
        + *tip* - The type of the account
        + *stanje* - The starting balance of the account
        + *idval* - The currency of the account
    + **Constraints**:
        + *kime*, *naziv* - The name of the account needs to be unique on a per-user basis
    + **Author**: Aleksandar Trajković 0071/2022
    """
    class Meta:
        model = Racun
        fields = ["naziv", "tip", "stanje", "idval"]
        labels = {
            "naziv": "Naziv",
            "tip": "Tip računa",
            "stanje": "Početno stanje",
            "idval": "Valuta",
        }
        error_messages = {
            "naziv": {
                "required": "Naziv računa je obavezan.",
                "max_length": "Naziv računa ne sme biti duži od 45 karaktera.",
                "unique": "Naziv računa mora biti jedinstven.",
            },
            "tip": {
                "required": "Tip računa je obavezan.",
                "invalid_choice": "Odabrali ste nevažeći tip računa.",
            },
            "stanje": {
                "invalid": "Početno stanje mora biti broj.",
            },
            "idval": {
                "invalid_choice": "Odabrali ste nevažeću valutu.",
            },
        }

    def clean(self):
        cleaned_data = super().clean()

        if cleaned_data.get('idval') is None:
            cleaned_data['idval'] = 1

        if cleaned_data.get('stanje') is None:
            cleaned_data['stanje'] = 0

        user = getattr(self.instance, "kime", None)
        if Racun.objects.filter(naziv=cleaned_data.get('naziv')).filter(kime=user).exists():
            raise forms.ValidationError("Naziv računa mora biti jedinstven.")

        return cleaned_data

class BudgetForm(ModelForm):
    """
    Model form for creating a new budget for a registered user

    + **Fields**:
        + *naziv* - The name of the budget
        + *iznos* - The goal for the budget
        + *idval* - The currency of the budget
        + *tip* - The type of the budget (either saving or spending)
        + *idkat* - The category of the budget
        + *datum* - The date of the transaction
        + *idrac* - The account to which the budget is connected

    + **Constraints**:
        + *kime*, *naziv* - The name of the budget needs to be unique on a per-user basis
    + **Author**: Mihajlo Urošević 0244/2022
    """
    class Meta:
        model = Budzet
        fields = ["naziv",  "iznos", "idval", "tip", "idkat", "datum", "idrac"]
        exclude = ["stanje"]

        labels = {
            "naziv": "Naziv budžeta",
            "idval": "Valuta",
            "tip": "Tip budžeta",
            "iznos" : "Iznos",
            "idkat": "Kategoria",
            "datum": "Datum početka",
            "idrac": "Račun",
        }

        error_messages = {
            "naziv": {
                "required": "Naziv računa je obavezan.",
                "max_length": "Naziv računa ne sme biti duži od 45 karaktera.",
                "unique": "Naziv računa mora biti jedinstven.",
            },
            "datum":{
                "invalid" : "Datum budžeta mora biti današnji ili u budućnosti",
                "invalid_choice" : "Datum budžeta mora biti današnji ili u budućnosti",
            }
        }
        widgets = {
            "idkat": autocomplete.ModelSelect2(
                url="/api/category_autocomplete?allowed_new=false"
            ),
            "datum": forms.DateInput(attrs={"type": "date"}),
        }
    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('idval') is None:
            cleaned_data['idval'] = 1
        if cleaned_data.get('iznos') is None:
            cleaned_data['iznos'] = 0
        if cleaned_data.get('tip') is None:
            cleaned_data['tip'] = 1
        date = cleaned_data.get('datum')
        today = datetime.today().date()
        if date < today:
            raise forms.ValidationError("Datum budžeta mora biti današnji ili u budućnosti")
        user = getattr(self.instance, "kime", None)
        if Budzet.objects.filter(naziv=cleaned_data.get('naziv')).filter(kime=user).exists():
            raise forms.ValidationError("Naziv budžeta mora biti jedinstven.")
        return cleaned_data

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['idval'].empty_label = None
        self.fields['tip'].empty_label = None
        self.fields['idrac'].queryset = Racun.objects.filter(kime=user)

class ProviderForm(forms.ModelForm):
    check_password = forms.CharField(widget=forms.PasswordInput(render_value=False), required=True,
                                     label="Povrda Lozinke")
    naziv = forms.CharField(required=True, label="Naziv pružaoca usluga")
    class Meta:
        model = Korisnik
        fields = ["kime", "email", "lozinka"]

        widgets = {
            "lozinka": forms.PasswordInput(),
        }
        labels = {
            "kime": "Korisničko ime",
            "email": "Email",
            "lozinka": "Lozinka",
        }

    field_order = ['kime', 'naziv', 'email', 'lozinka', 'check_password']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("lozinka")
        password_check = cleaned_data.get("check_password")
        if PruzalacUsluga.objects.filter(naziv=cleaned_data.get('naziv')).exists():
            raise forms.ValidationError("Pružalac usluga sa datim nazivom već postoji")
        if password != password_check:
            raise forms.ValidationError("Lozinka i potvrda lozinke moraju biti isti")
        return cleaned_data


class TransactionForm(ModelForm):
    """
    Model form for creating a new transaction or editing an existing one for a registered user

    + **Fields**:
        + *naziv* - The name of the transaction
        + *idkat* - The category of the transaction
        + *iznos* - The monetary amount of the transaction
        + *idval* - The currency of the transaction
        + *datum* - The date of the transaction
        + *tip* - The type of the transaction (either expense, income or transfer)
        + *racsa* - The account from which money is taken
        + *racna* - The account to which money is passed
    + **Constraints**:
        + *racsa*, *racna* - The account has to belong to the user
        + *iznos* - The monetary amount must be positive
    + **Author**: Aleksandar Trajković 0071/2022
    """

    class Meta:
        model = Transakcija
        fields = ["naziv", "idkat", "iznos", "idval", "datum", "tip", "racsa", "racna"]
        labels = {
            "naziv": "Naziv",
            "idkat": "Kategorija",
            "iznos": "Iznos",
            "datum": "Datum",
            "idval": "Valuta",
            "tip": "Tip transakcije",
            "racsa": "Račun sa",
            "racna": "Račun na"
        }

        widgets = {
            "idkat": autocomplete.ModelSelect2(
                url="/api/category_autocomplete?allowed_new=true"
            ),
            "datum": forms.DateInput(attrs={"type": "date"}),
        }

        error_messages = {
            "naziv": {
                "required": "Naziv transakcije je obavezan.",
                "max_length": "Naziv transakcije ne sme biti duži od 45 karaktera."
            },
            "tip": {
                "required": "Tip transakcije je obavezan.",
                "invalid_choice": "Odabrali ste nevažeći tip transakcije.",
            },
            "idkat": {
                "required": "Kategorija je obavezna.",
                "invalid_choice": "Izabrali ste nevažeću kategoriju"
            },
            "iznos": {
                "required": "Iznos je obavezan.",
                "invalid": "Iznos mora biti broj.",
                "min_value": "Iznos mora biti pozitivan broj."
            },
            "datum": {
                "required": "Datum je obavezan.",
                "invalid": "Datum mora biti datum."
            },
            "idval": {
                "required": "Valuta je obavezna.",
                "invalid_choice": "Izabrali ste nevažeću valutu."
            },
            "racsa": {
                "invalid_choice": "Izabrali ste nepostojeći račun"
            },
            "racna": {
                "invalid_choice": "Izabrali ste nepostojeći račun"
            },
        }

    def clean(self):
        cleaned_data = super().clean()
        tip = cleaned_data.get("tip")
        racsa = cleaned_data.get("racsa")
        racna = cleaned_data.get("racna")

        if tip and tip.naziv == "Prihod" and not racna:
            self.add_error("racna", "Prihod mora imati račun na koji ide novac.")
        elif tip and tip.naziv == "Rashod" and not racsa:
            self.add_error("racsa", "Rashod mora imati račun sa kojeg se troši novac.")
        elif tip and tip.naziv == "Transfer":
            if not racsa:
                self.add_error("racsa", "Transfer mora imati račun na koji ide novac.")
            if not racna:
                self.add_error("racna", "Transfer mora imati račun sa koga se troši novac.")
            if racsa and racna and racsa == racna:
                self.add_error("racna", "Transfer ne može da se obavi sa jednog na isti račun.")

        return cleaned_data

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)

        def idkat_clean(value):
            if not value or not value.strip():
                raise forms.ValidationError("Kategorija je obavezna.")

            try:
                category = Kategorija.objects.get(idkat=int(value))
            except (Kategorija.DoesNotExist,ValueError):
                category = Kategorija.objects.create(naziv=value.replace("__new__", "", 1))
            return category

        self.fields["idkat"].clean = idkat_clean
        self.fields['idval'].empty_label = None
        self.fields['tip'].empty_label = None
        self.fields["racsa"].queryset = Racun.objects.filter(kime=user)
        self.fields["racna"].queryset = Racun.objects.filter(kime=user)

class ReportForm(forms.Form):
    """
    Form for generating a transaction report for a registered user

    + **Fields**:
        + *period* - The period used to filter the transactions, either all(WHOLE_HISTORY), for a date(DAY), for a month(MONTH) or for a year(YEAR)
        + *date* - The date to filter the transactions, if the period is DAY, otherwise it's not visible
        + *month* - The month to filter the transactions, if the period is MONTH, otherwise it's not visible
        + *year* - The year to filter the transactions, if the period is YEAR, otherwise it's not visible
        + *category* - The category to filter the transactions
        + *type* - The type of the transaction (either expense, income or transfer) to filter the transactions
        + *account* - The account to filter the transactions
        + *currency* - The currency to filter the transactions
    + **Constraints**:
        + *date* - If the period is DAY, this field is required, otherwise it's not visible
        + *month* - If the period is MONTH, this field is required, otherwise it's not visible
        + *year* - If the period is YEAR, this field is required, otherwise it's not visible
        + *account* - The account has to belong to the user
    + **Author**: Aleksandar Trajković 0071/2022
    """
    PERIOD_CHOICES = [ReportGenerator.WHOLE_HISTORY, ReportGenerator.DAY, ReportGenerator.MONTH, ReportGenerator.YEAR]
    period = forms.ChoiceField(choices=PERIOD_CHOICES, label="Period", required=True)
    date = forms.DateField(label="Datum", widget=forms.DateInput(attrs={"type": "date"}), required=False)
    month = forms.IntegerField(min_value=1, max_value=12, label="Mesec", required=False)
    year = forms.IntegerField(min_value=1970, max_value=9999, label="Godina", required=False)
    category = forms.ModelChoiceField(
        queryset=Kategorija.objects.all(),
        widget=autocomplete.ModelSelect2(
            url="/api/category_autocomplete?allowed_new=false",
            attrs={
                "data-placeholder":"Sve kategorije",
                "data-allow-clear":"true"
            }
        ),
        label="Kategorija",
        required=False
    )
    type = forms.ModelChoiceField(
        queryset=TipTransakcija.objects.all(),
        label="Tip transakcije",
        required=False,
        empty_label="Svi tipovi transakcija"
    )
    account = forms.ModelChoiceField(
        queryset=Racun.objects.none(),
        label="Račun",
        required=False,
        empty_label="Svi računi"
    )
    currency = forms.ModelChoiceField(
        queryset=Valuta.objects.all(),
        label="Valuta",
        required=False,
        empty_label="Sve valute"
    )

    class Meta:
        error_messages = {
            "period": {
                "required": "Period je obavezan.",
                "invalid_choice": "Izabrali ste nevažeći period."
            },
            "date": {
                "invalid": "Izabrali ste nevažeći datum.",
            },
            "month": {
                "invalid": "Izabrali ste nevažeći mesec. (Validan opseg vrednosti [1,12])"
            },
            "year": {
                "invalid": "Izabrali ste nevažeću godinu (Validan opseg vrednosti [1970, 9999])."
            },
            "account": {
                "invalid_choice": "Izabrali ste nevažeći račun."
            },
            "category": {
                "invalid_choice": "Izabrali ste nevažeću kategoriju."
            },
            "type": {
                "invalid_choice": "Izabrali ste nevažeći tip transakcije."
            }
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["account"].queryset = Racun.objects.filter(kime=user)

    def clean(self):
        cleaned_data = super().clean()
        period = cleaned_data.get("period")
        if period == ReportGenerator.DAY[0]:
            if cleaned_data.get("date") is None:
                self.add_error("date", "Morate izabrati neki datum.")
        elif period == ReportGenerator.MONTH[0]:
            if cleaned_data.get("month") is None:
                self.add_error("month", "Morate izabrati neki mesec.")
        elif period == ReportGenerator.YEAR[0]:
            if cleaned_data.get("year") is None:
                self.add_error("year", "Morate izabrati neku godinu.")

        return cleaned_data

class UserServiceForm(forms.ModelForm):
    """
    Model form for creating a user-defined service for a registered user

    Along with the service, this form also creates a subscription and a deadline for it.

    + **Fields**:
        + *naziv* - The name of the service
        + *cena* - The price of the service
        + *puta* - The number of times in a/per period the subscription is charged
        + *period* - The period of the repetition of the service (either PER_MONTH, IN_MONTHS, PER_YEAR, IN_YEARS)
        + *start_date* - The date when the user's subscription should start
    + **Constraints**:
        + *naziv* - The name of the service needs to be unique on a per-user basis
        + *puta* - The limits for repetition based on the period can be seen in *repetition_limits*
    + **Author**: Aleksandar Trajković 0071/2022
    """
    start_date = forms.DateField(label="Datum početka pretplate", widget=forms.DateInput(attrs={"type": "date"}))
    repetition_limits = {
        Usluga.PER_MONTH[0] :  [1, 28],
        Usluga.IN_MONTHS[0] : [1, 24],
        Usluga.PER_YEAR[0] : [1, 12],
        Usluga.IN_YEARS[0] : [1, 10]
    }

    class Meta:
        model = Usluga
        fields = ["naziv", "cena", "puta", "period"]
        labels = {
            "naziv": "Naziv",
            "cena": "Cena",
            "puta": "Puta",
            "period": "Period"
        }
        error_messages = {
            "naziv": {
                "required": "Naziv je obavezan.",
            },
            "cena": {
                "required": "Cena je obavezna.",
                "invalid": "Cena mora biti broj."
            },
            "puta": {
                "required": "Broj ponavaljanja(puta) je obavezan.",
                "invalid": "Broj ponavljanja mora biti broj."
            },
            "period": {
                "required": "Period ponavljanja je obavezan.",
                "invalid_choice": "Izabrali ste nevažeći period ponavljanja."
            },
            "start_date": {
                "required": "Datum početka pretplate je obavezan.",
                "invalid": "Datum početka pretplate mora biti datum."
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['puta'].widget.attrs.update({'class': 'subinput'})
        period = self.data.get("period")
        limits = self.repetition_limits.get(period)
        if limits:
            self.fields['puta'].min_value = limits[0]
            self.fields['puta'].max_value = limits[1]

    def clean(self):
        cleaned_data = super().clean()

        user = getattr(self.instance, "kime", None)
        if Usluga.objects.filter(naziv=cleaned_data.get('naziv')).filter(kime=user).exists():
            raise forms.ValidationError("Naziv usluge mora biti jedinstven.")

        return cleaned_data

class ProviderServiceForm(forms.ModelForm):
    """
    Model form for creating a provider service

    + **Fields**:
        + *naziv* - The name of the service
        + *cena* - The price of the service
        + *puta* - The number of times in a/per period the subscription is charged
        + *period* - The period of the repetition of the service (either PER_MONTH, IN_MONTHS, PER_YEAR, IN_YEARS)
    + **Constraints**:
        + *naziv* - The name of the service needs to be unique on a per-user basis
        + *puta* - The limits for repetition based on the period can be seen in *repetition_limits*
    + **Author**: Mihajlo Urošević 0244/2022
    """

    repetition_limits = {
        Usluga.PER_MONTH[0]: [1, 28],
        Usluga.IN_MONTHS[0]: [1, 24],
        Usluga.PER_YEAR[0]: [1, 12],
        Usluga.IN_YEARS[0]: [1, 10]
    }

    class Meta:
        model = Usluga
        fields = ["naziv", "cena", "puta", "period"]
        labels = {
            "naziv": "Naziv",
            "cena": "Cena",
            "puta": "Puta",
            "period": "Period"
        }
        error_messages = {
            "naziv": {
                "required": "Naziv je obavezan.",
            },
            "cena": {
                "required": "Cena je obavezna.",
                "invalid": "Cena mora biti broj."
            },
            "puta": {
                "required": "Broj ponavaljanja(puta) je obavezan.",
                "invalid": "Broj ponavljanja mora biti broj."
            },
            "period": {
                "required": "Period ponavljanja je obavezan.",
                "invalid_choice": "Izabrali ste nevažeći period ponavljanja."
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['puta'].widget.attrs.update({'class': 'subinput'})
        period = self.data.get("period")
        limits = self.repetition_limits.get(period)
        if limits:
            self.fields['puta'].min_value = limits[0]
            self.fields['puta'].max_value = limits[1]

    def clean(self):
        cleaned_data = super().clean()
        user = getattr(self.instance, "kime", None)
        if Usluga.objects.filter(naziv=cleaned_data.get('naziv')).filter(kime=user).exists():
            raise forms.ValidationError("Naziv usluge mora biti jedinstven.")



class TransactionFilterForm(forms.Form):
    """
    Form for filtering transactions on :view:`transaction_list`

    + **Fields**:
        + *name* - A part of the name of the transaction to filter transactions
        + *amount_from* - The lower inclusive amount bound to filter transactions from
        + *amount_to* - The upper inclusive amount bound to filter transactions until
        + *transaction_type* - The type of transaction to filter transactions
    + **Author**: Aleksandar Trajković 0071/2022
    """
    name = forms.CharField(required=False, label="Naziv")
    amount_from = forms.FloatField(required=False, label="Iznos od", min_value=0)
    amount_to = forms.FloatField(required=False, label="Iznos do", min_value=0)
    transaction_type = forms.ModelChoiceField(queryset=TipTransakcija.objects.all(), required=False, label="Tip transakcije")

class PaymentConfirmationFilterForm(forms.Form):
    """
    Form for filtering transactions on :view:`payment_confirmation`

    + **Fields**:
        + *name* - A part of the name of the transaction to filter transactions
        + *category* - The category to filter transactions
        + *account* - The account to filter transactions
        + *date_from* - The lower inclusive date bound to filter transactions from
        + *date_to* - The upper inclusive date bound to filter transactions until
    + **Constraints**:
        + *account* - The account has to belong to the user
    + **Author**: Aleksandar Trajković 0071/2022
    """
    name = forms.CharField(required=False, label="Naziv")
    category = forms.ModelChoiceField(
        queryset=Kategorija.objects.all(),
        widget=autocomplete.ModelSelect2(
            url="/api/category_autocomplete?allowed_new=false",
            attrs={
                "data-placeholder": "Sve kategorije",
                "data-allow-clear": "true"
            }
        ),
        label="Kategorija",
        required=False
    )
    account = forms.ModelChoiceField(queryset=Racun.objects.none(), label="Račun", required=False, empty_label="Svi računi")
    date_from = forms.DateField(label="Datum od", required=False, widget=forms.DateInput(attrs={"type": "date"}))
    date_to = forms.DateField(label="Datum do", required=False, widget=forms.DateInput(attrs={"type": "date"}))

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["account"].queryset = Racun.objects.filter(kime=user)

class PaymentConfirmationForm(forms.Form):
    """
    Form for confirming a payment for a subscription

    + **Fields**:
        + *transaction* - The transaction to confirm the payment
    + **Constraints**:
        + *transaction* - The transaction has to have the same amoutn as the deadline's price, has to be an expense and the account from which it was made has to belong to the user
    + **Author**: Aleksandar Trajković 0071/2022
    """
    transaction = forms.ModelChoiceField(
        queryset=TipTransakcija.objects.none(),
        label = "Transakcija",
        required=True,
        error_messages={
            "invalid_choice": "Izabrali ste nevažeću transakciju za dato dugovanje."
        }
    )

    def __init__(self, transactions, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["transaction"].queryset = transactions

class RegisterForm(forms.ModelForm):
    check_password = forms.CharField(widget=forms.PasswordInput(render_value=False), required=True,
                                     label="Povrda Lozinke")
    class Meta:
        model = Korisnik
        fields = ["kime", "email", "lozinka"]

        error_messages = {
            'kime' : {
                'unique' : "Korisničko ime mora biti jedinstveno"
            }
        }


        widgets = {
            "lozinka": forms.PasswordInput(),
        }
        labels = {
            "kime" : "Korisničko ime",
            "email" : "Email",
            "lozinka": "Lozinka",
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("lozinka")
        password_check = cleaned_data.get("check_password")
        if password != password_check:
            raise forms.ValidationError("Lozinka i potvrda lozinke moraju biti isti")
        return cleaned_data

