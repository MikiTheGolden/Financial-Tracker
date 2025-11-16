# Authors:
# Aleksandar Trajković 0071/2022
# Mihajlo Urošević 0244/2022
import calendar
from datetime import datetime, date

from dateutil.relativedelta import relativedelta
from django.db.models import Max
from django.utils import timezone

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin


from django.db import models
from django.core.validators import MinValueValidator

from api.currency_convertor import CurrencyConvertor

# Create your models here.


class TipBudzet(models.Model):
    """
    Model for the table *TipBudzet*, representing a budget type
    """
    idtip_budzet = models.AutoField(
        primary_key=True,
        verbose_name='ID',
        help_text="The id of the budget type"
    )
    naziv = models.CharField(
        max_length=45,
        blank=True,
        null=True,
        verbose_name='Name',
        help_text="The name of the budget type"
    )

    class Meta:
        managed = True
        db_table = 'Tip_budzet'

    def __str__(self):
        return self.naziv

class Budzet(models.Model):
    """
    Model for the table *Budžet*, representing a user's budget
    """
    idbud = models.AutoField(
        db_column='idBud',
        primary_key=True,
        verbose_name='ID',
        help_text="The id of the budget"
    )
    naziv = models.CharField(
        max_length=45,
        verbose_name='Name',
        help_text="The user-defined name of the budget"
    )
    iznos = models.FloatField(
        verbose_name='Amount',
        help_text="The amount the user is targeting to save/spend"
    )

    stanje = models.FloatField(
        verbose_name='Stanje',
        help_text="The amount the user hase saved/spent",
        db_column='stanje',
        null=True,
        blank=True
    )
    tip = models.ForeignKey(
        TipBudzet,
        models.DO_NOTHING,
        db_column='tip',
        verbose_name='Budget type',
        help_text="The type of the budget, either spending or saving"
    )
    datum = models.DateField(
        verbose_name='Date',
        help_text="The date until when the budgetting is tracked"
    )
    idval = models.ForeignKey(
        'api.Valuta',
        models.DO_NOTHING,
        db_column='idVal',
        verbose_name='Currency',
        help_text="The currency in which the user is budgeting"
    )
    idkat = models.ForeignKey(
        'api.Kategorija',
        models.DO_NOTHING,
        db_column='idKat',
        blank=True,
        null=True,
        verbose_name='Transaction category',
        help_text="The transaction category for which the user is budgeting(if null, the budget applies to all categories)"
    )
    idrac = models.ForeignKey(
        'Racun',
        models.DO_NOTHING,
        db_column='idRac',
        blank=True,
        null=True,
        verbose_name='Account',
        help_text="The account for which the user is budgeting(if null, the budget applies to all accounts)"
    )
    kime = models.ForeignKey(
        'RegKorisnik',
        models.DO_NOTHING,
        db_column='kIme',
        verbose_name='Registered user',
        help_text="The registered user who owns the budget"
    )

    class Meta:
        managed = True
        db_table = 'Budzet'
        unique_together = (('naziv', 'kime'),)


class Dugovanje(models.Model):
    """
    Model for the table *Dugovanje*, representing a user's due payments for a subscription
    """
    iddug = models.AutoField(
        db_column='idDug',
        primary_key=True,
        verbose_name='ID',
        help_text="The id of the subscription due deadline"
    )
    idpre = models.ForeignKey(
        'Pretplata',
        models.DO_NOTHING,
        db_column='idPre',
        verbose_name='Subscription',
        help_text="The subscription for which the user is due"
    )
    rbr = models.IntegerField(
        db_column='rBr',
        verbose_name="Ordinal number",
        help_text="The ordinal number of the subscription's due deadline"
    )
    datum = models.DateField(
        verbose_name='Date',
        help_text="The date until when the subscription's payment is due"
    )
    cena = models.FloatField(
        verbose_name='Price',
        help_text="The price of the subscription that's due"
    )
    idtra = models.ForeignKey(
        'Transakcija',
        models.DO_NOTHING,
        db_column='idTra',
        null=True,
        verbose_name='Transaction',
        help_text="The transaction that confirm's the user's payment of the subscription"
    )

    poruka = models.CharField(
        db_column='poruka',
        max_length=255,
        verbose_name='Poruka',
        help_text="The message of the subscription",
        null=True,
        blank=True,
        default=None
    )

    class Meta:
        managed = True
        db_table = 'Dugovanje'
        unique_together = (('idpre', 'rbr'),)


class Korisnik(models.Model):
    username = None
    kime = models.CharField(db_column='kIme', primary_key=True, max_length=45)  # Field name made lowercase.
    lozinka = models.CharField(max_length=45)
    email = models.CharField(max_length=45)
    USERNAME_FIELD = 'kime'

    REQUIRED_FIELDS = ['lozinka']
    class Meta:
        managed = True
        db_table = 'Korisnik'


class Pretplata(models.Model):
    """
    Model for the table *Preplata*, representing a user's subscription to a service
    """
    idpre = models.AutoField(
        db_column='idPre',
        primary_key=True,
        verbose_name='ID',
        help_text="The id of the subscription"
    )
    kime = models.ForeignKey(
        'RegKorisnik',
        models.DO_NOTHING,
        db_column='kIme',
        verbose_name='Registered user',
        help_text="The registered user who owns the subscription"
    )
    idusl = models.ForeignKey(
        'Usluga',
        models.DO_NOTHING,
        db_column='idUsl',
        verbose_name='Service',
        help_text="The service to which the user is subscribed"
    )
    datum = models.DateField(
        verbose_name='Date',
        help_text="The start date of the subscription"
    )
    cena = models.FloatField(
        verbose_name='Price',
        help_text="The price of the subscription"
    )

    dugovanja = 0

    @property
    def current_deadline(self):
        """
        Method for getting the most recent due payment for a subscription

        + **Returns**: The most recent due payment
        + **Author**: Aleksandar Trajković 0071/2022
        """
        result = self.dugovanje_set.order_by('-datum').first()
        return result

    def deadlines_this_period(self):
        """
        Method for getting the number of deadlines that have been created this month/year

        This method only makes sense in case the period for the service is per_month or per_year. In
        other cases, it returns 0.

        + **Returns**: The number of deadlines this month/year
        + **Author**: Aleksandar Trajković 0071/2022
        """
        if self.idusl.period == Usluga.PER_MONTH[0]:
            return self.dugovanje_set.filter(datum__gte=date(date.today().year, date.today().month, 1)).count()
        elif self.idusl.period == Usluga.PER_YEAR[0]:
            return self.dugovanje_set.filter(datum__gte=date(date.today().year, 1, 1)).count()
        return 0

    def next_deadline(self):
        """
        Method for getting the date for the next due payment for a subscription

        + **Returns**: The date for the next due payment
        + **Author**: Aleksandar Trajković 0071/2022
        """
        delta = self.idusl.get_deadline_delta(self.deadlines_this_period())
        return date.today() + delta

    def next_num(self):
        """
        Method for getting the next ordinal number for a due subscription payment

        + **Returns**: The next ordinal number for a due subscription payment
        + **Author**: Aleksandar Trajković 0071/2022
        """
        next_num = Dugovanje.objects.filter(idpre=self).aggregate(Max("rbr")).get("rbr__max")
        if next_num is None:
            next_num = 1
        else:
            next_num += 1
        return next_num

    class Meta:
        managed = True
        db_table = 'Pretplata'


class PruzalacUsluga(models.Model):
    kime = models.OneToOneField(Korisnik, models.DO_NOTHING, db_column='kIme', primary_key=True)  # Field name made lowercase.
    naziv = models.CharField(unique=True, max_length=45)

    class Meta:
        managed = True
        db_table = 'Pruzalac_usluga'


class Racun(models.Model):
    """
    Model for the table *Racun*, representing a user's account, weather in a bank or in cash
    """
    idrac = models.AutoField(
        db_column='idRac',
        primary_key=True,
        verbose_name='ID',
        help_text="The id of the account"
    )
    naziv = models.CharField(
        max_length=45,
        blank=False,
        verbose_name='Name',
        help_text="The name of the account"
    )
    tip = models.ForeignKey(
        'TipRacun',
        models.DO_NOTHING,
        db_column='tip',
        blank=False,
        default=1,
        verbose_name='Account type',
        help_text="The type of the account"
    )
    stanje = models.FloatField(
        db_column='Stanje',
        blank=True,
        verbose_name='Balance',
        help_text="The balance of the account"
    )
    idval = models.ForeignKey(
        'api.Valuta',
        models.DO_NOTHING,
        db_column='idVal',
        default=1,
        verbose_name='Currency',
        help_text="The currency of the account"
    )
    kime = models.ForeignKey(
        'RegKorisnik',
        models.DO_NOTHING,
        db_column='kIme',
        verbose_name='Registered user',
        help_text="The registered user who owns the account"
    )

    class Meta:
        managed = True
        db_table = 'Racun'
        unique_together = (('kime', 'naziv'),)

    def __str__(self):
        return self.naziv


class RegKorisnik(models.Model):
    kime = models.OneToOneField(Korisnik, models.DO_NOTHING, db_column='kIme', primary_key=True)  # Field name made lowercase.

    class Meta:
        managed = True
        db_table = 'Reg_korisnik'





class TipRacun(models.Model):
    """
    Model for the table *TipRacun*, representing an account type
    """
    idtip_racun = models.AutoField(
        primary_key=True,
        verbose_name='ID',
        help_text="The id of the account type"
    )
    naziv = models.CharField(
        max_length=45,
        blank=True,
        null=True,
        verbose_name='Name',
        help_text="The name of the account type"
    )

    def __str__(self):
        return self.naziv

    class Meta:
        managed = True
        db_table = 'Tip_racun'


class TipTransakcija(models.Model):
    """
    Model for the table *TipTransakcija*, representing a transaction type
    """
    idtip_transakcija = models.AutoField(
        primary_key=True,
        verbose_name='ID',
        help_text="The id of the transaction type"
    )
    naziv = models.CharField(
        max_length=45,
        blank=True,
        null=True,
        verbose_name='Name',
        help_text="The name of the transaction type"
    )

    class Meta:
        managed = True
        db_table = 'Tip_transakcija'

    def __str__(self):
        return self.naziv


class Transakcija(models.Model):
    """
    Model for the table *Transakcija*, representing a transaction
    """
    idtra = models.AutoField(
        db_column='idTra',
        primary_key=True,
        verbose_name='ID',
        help_text="The id of the transaction"
    )
    naziv = models.CharField(
        max_length=45,
        verbose_name='Name',
        help_text="The name of the transaction"
    )
    iznos = models.FloatField(
        validators=[MinValueValidator(0.01)],
        verbose_name='Amount',
        help_text="The amount of the transaction"
    )
    datum = models.DateField(
        verbose_name='Date',
        help_text="The date of the transaction"
    )
    tip = models.ForeignKey(
        TipTransakcija,
        models.DO_NOTHING,
        db_column='tip',
        blank=False,
        verbose_name='Transaction type',
        help_text="The type of the transaction(either income, expense or transfer)"
    )
    racsa = models.ForeignKey(
        Racun,
        models.DO_NOTHING,
        db_column='racSa',
        blank=True,
        null=True,
        verbose_name='From account',
        help_text="The account from which the money is taken"
    )
    racna = models.ForeignKey(
        Racun,
        models.DO_NOTHING,
        db_column='racNa',
        related_name='transakcija_racna_set',
        blank=True,
        null=True,
        verbose_name='To account',
        help_text="The account to which the money is sent"
    )
    idkat = models.ForeignKey(
        "api.Kategorija",
        models.DO_NOTHING,
        db_column='idKat',
        blank=False,
        null=True,
        verbose_name='Category',
        help_text="The category of the transaction"
    )
    idval = models.ForeignKey(
        'api.Valuta',
        models.DO_NOTHING,
        db_column='idVal',
        blank=False,
        verbose_name='Currency',
        help_text="The currency of the transaction"
    )

    class Meta:
        managed = True
        db_table = 'Transakcija'

    def update_budgets(self, cc, prev):
        """
        Method for updating the balance of the budgets.

        Updates the balance of the budgets based on the transaction type and currency.
        + **Parameters:**
            + *cc*: Currency converter
            + *prev*: Previous balance
        + **Author**: Mihajlo Urošević 0244/2022
        """

        frm = self.idval.idval
        date = self.datum.strftime("%d.%m.%Y")
        if self.tip.naziv.lower() == "rashod":
            budgets = Budzet.objects.filter(kime=self.racsa.kime, tip=TipBudzet.objects.get(naziv__iexact="potrošnja"))
            for budget in budgets:
                if self.datum < budget.datum:
                    continue
                acc_match = (budget.idrac is None) or (budget.idrac == self.racsa)
                cat_match = (budget.idkat is None) or (budget.idkat == self.idkat)
                if acc_match and cat_match:
                    budget.stanje = round(budget.stanje + cc.convert(frm, budget.idval.idval, self.iznos, date) - cc.convert(frm, budget.idval.idval, prev, date), 2)
                    budget.save()
        elif self.tip.naziv.lower() == "prihod":
            budgets = Budzet.objects.filter(kime=self.racna.kime, tip=TipBudzet.objects.get(naziv__iexact="štednja"))
            for budget in budgets:
                if self.datum < budget.datum:
                    continue
                acc_match = (budget.idrac is None) or (budget.idrac == self.racna)
                cat_match = (budget.idkat is None) or (budget.idkat == self.idkat)
                if acc_match and cat_match:
                    budget.stanje = round(budget.stanje + cc.convert(frm, budget.idval.idval, self.iznos, date) - cc.convert(frm, budget.idval.idval, prev, date), 2)
                    budget.save()


    def update_balance(self, prev = 0):
        """
        Method for updating the balances of the accounts.

        Updates the balances of the accounts based on the transaction type and currency.

        + **Parameters**:
            + *prev* - The previous transaction amount
        + **Author**: Aleksandar Trajković 0071/2022
        """
        frm = self.idval.idval
        cc = CurrencyConvertor()
        date = self.datum.strftime("%d.%m.%Y")
        self.update_budgets(cc, prev)
        if self.racsa is not None:
            to = self.racsa.idval.idval
            iznossa = cc.convert(frm, to, self.iznos, date)
            prevsa = cc.convert(frm, to, prev, date)
        if self.racna is not None:
            to = self.racna.idval.idval
            iznosna = cc.convert(frm, to, self.iznos, date)
            prevna = cc.convert(frm, to, prev, date)
        if self.tip.naziv.lower() == "prihod":
            if self.racsa is not None:
                self.racsa = None
                self.save()
            self.racna.stanje += iznosna - prevna
            self.racna.save()
        elif self.tip.naziv.lower() == "rashod":
            if self.racna is not None:
                self.racna = None
                self.save()
            self.racsa.stanje -= iznossa - prevsa
            self.racsa.save()
        else:
            self.racsa.stanje -= iznossa - prevsa
            self.racna.stanje += iznosna - prevna
            self.racsa.save()
            self.racna.save()

    def get_user(self):
        """
        Method for getting the owner of the transaction.

        + **Returns**: The owner of the transaction
        + **Author**: Aleksandar Trajković 0071/2022
        """
        if self.tip.naziv.lower() == "prihod":
            return self.racna.kime
        else:
            return self.racsa.kime

    def mutate(self, account):
        """
        Method for updating the transaction after an account deletion

        If the transaction is an income or an expense, it will be deleted.
        If it is a transfer, it will be convereted to either an expense or
        an income depending on which account got deleted.

        + **Parameters**:
            + *account* - The account being deleted
        + **Author**: Aleksandar Trajković 0071/2022
        """
        if self.tip.naziv.lower() == "prihod" and self.racna == account:
            self.delete()
        elif self.tip.naziv.lower() == "rashod" and self.racsa == account:
            self.delete()
        elif self.tip.naziv.lower() == "transfer" and self.racsa == account:
            self.tip = TipTransakcija.objects.get(naziv__iexact="prihod")
            self.racsa = None
            self.save()
        elif self.tip.naziv.lower() == "transfer" and self.racna == account:
            self.tip = TipTransakcija.objects.get(naziv__iexact="rashod")
            self.racna = None
            self.save()

    def __str__(self):
        return f"{self.naziv} - {self.iznos} {self.idval.naziv} ({self.datum})"

class Usluga(models.Model):
    """
    Model for the table *Usluga*, representing a service
    """
    PER_MONTH = ("pm", "puta mesečno")
    IN_MONTHS = ("im", "meseca/i jednom")
    PER_YEAR = ("py", "puta godišnje")
    IN_YEARS = ("iy", "godine/a jednom")
    PERIOD_CHOICES = [PER_MONTH, IN_MONTHS, PER_YEAR, IN_YEARS]

    idusl = models.AutoField(
        db_column='idUsl',
        primary_key=True,
        verbose_name='ID',
        help_text="The id of the service",
    )
    naziv = models.CharField(
        max_length=45,
        verbose_name='Name',
        help_text="The name of the service",
    )
    cena = models.FloatField(
        verbose_name='Price',
        help_text="The price of the service",
    )
    puta = models.IntegerField(
        verbose_name='Repetitions',
        help_text="The number of period repetitions/repetitions per period a payment is due for the service",
    )
    period = models.CharField(
        max_length=2,
        choices=PERIOD_CHOICES,
        verbose_name='Period',
        help_text="The period of the service",
    )
    kime = models.ForeignKey(
        Korisnik,
        models.DO_NOTHING,
        db_column='kIme',
        verbose_name='Owner',
        help_text="The owner of the service, usually a service provider, but can be a registered user",
    )

    @property
    def pretty_provider(self):
        """
        Method for getting the name of owner of the service.

        A user can only see services made by them or by the service provider,
        so for services made by a service provider, their name is shown. If the
        user owns the service, it shows the owner as *me*.

        + **Returns**: The name of the owner of the transaction
        + **Author**: Aleksandar Trajković 0071/2022
        """
        try:
            provider = PruzalacUsluga.objects.get(kime=self.kime)
            return provider.naziv
        except PruzalacUsluga.DoesNotExist:
            try:
                RegKorisnik.objects.get(kime=self.kime)
                return "Ja"
            except RegKorisnik.DoesNotExist:
                return "Nepoznat"

    @property
    def user_defined(self):
        """
        Method for checking if the service is defined by a registered user.

        + **Returns**: True if the method is defined by a registered user, otherwise False
        + **Author**: Aleksandar Trajković 0071/2022
        """
        return not PruzalacUsluga.objects.filter(kime=self.kime).exists()

    @property
    def __per_month_delta(self):
        """
        Method for getting the time deltas between the due payments for a subscription for a month.

        For example, if the repetition number is 3 and the current month has 31 days, this
        method returns [10, 10, 11] and if the last payment was on the 25th, the next one will be
        on the 5th, the next on the 15th and the last one for the month on the 26th.

        + **Returns**: A list of time deltas between the due payments for a subscription for the current month
        + **Author**: Aleksandar Trajković 0071/2022
        """
        today = datetime.today()
        year = today.year
        month = today.month

        total_days = calendar.monthrange(year, month)[1]
        base = total_days // self.puta
        remainder = total_days % self.puta

        deltas = [base] * self.puta
        for i in range(remainder):
            deltas[-(i + 1)] += 1

        return deltas

    @property
    def __per_year_delta(self):
        """
        Method for getting the time deltas between the due payments for a subscription for a year.

        For example, if the repetition number is 3 and the current year has 365 days, this
        method returns [121, 122, 122] and if the last payment was on December 25th, the next one will be
        on April 25th, the next on August 25th and the last one for the year on December 25th.

        + **Returns**: A list of time deltas between the due payments for a subscription for the current year
        + **Author**: Aleksandar Trajković 0071/2022
        """
        today = datetime.today()
        year = today.year

        total_days = 365 if not calendar.isleap(year) else 366
        base = total_days // self.puta
        remainder = total_days % self.puta

        deltas = [base] * self.puta
        for i in range(remainder):
            deltas[-(i + 1)] += 1

        return deltas

    def get_deadline_delta(self, deadlines_this_period):
        """
        Method for getting the deadline delta between the current and next due payment for a subscription.

        + **Parameters**:
            + *deadlines_this_period* - If the period is PER_MONTH, this is the number of deadlines this month, if the period is PER_YEAR, this is the number of deadlines this year, otherwise this is ignored
        + **Returns**: The time delta until the next due payment for a subscription
        + **Author**: Aleksandar Trajković 0071/2022
        """
        if self.period == self.PER_MONTH[0]:
            deltas = self.__per_month_delta
            return relativedelta(days=deltas[deadlines_this_period])
        elif self.period == self.IN_MONTHS[0]:
            return relativedelta(months=self.puta)
        elif self.period == self.PER_YEAR[0]:
            deltas = self.__per_year_delta
            return relativedelta(days=deltas[deadlines_this_period])
        else:
            return relativedelta(years=self.puta)


    class Meta:
        managed = True
        db_table = 'Usluga'
        unique_together = (('naziv', 'kime'),)
