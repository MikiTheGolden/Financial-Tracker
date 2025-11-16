# Author: Aleksandar Trajković 0071/2022

import csv
from abc import abstractmethod

from django.db.models import Q
from django.http import HttpResponse, JsonResponse

from api.currency_convertor import CurrencyConvertor
from api.models import DEFAULT_CURRENCY, Valuta
from webapp.models import Transakcija, TipTransakcija

class ReportBuilder:
    """
    Class for generating the transaction report
    + **Author**: Aleksandar Trajković 0071/2022
    """
    def __init__(self, user):
        self.filters = []
        self.total = 0
        self.user = user

    @abstractmethod
    def getFileName(self):
        """
        Method for generating the file name of the report
        + **Author**: Aleksandar Trajković 0071/2022
        """
        pass

    def writeReport(self, writer):
        """
        Method for generating report

        Firstly we apply all the filters a list of all the user's transactions. Then we
        order by date and transaction id. Finally, we write all the rows in the csv file.
        At the end of the file, the total for all transactions is also appended.

        + **Parameters**:
            + *writer* - a csv writer
        + **Returns**: A list of all categories starting with *q*, and if there is none, a new category with the name *q*
        + **Author**: Aleksandar Trajković 0071/2022
        """

        writer.writerow(["Naziv", "Datum", "Iznos", "Valuta", "Sa računa", "Na račun"])
        rsd = Valuta.objects.get(naziv__iexact=DEFAULT_CURRENCY).idval
        transactions = Transakcija.objects.filter(
            (Q(racsa__isnull=False) & Q(racsa__kime=self.user)) |
            (Q(racna__isnull=False) & Q(racna__kime=self.user))
        )
        for f in self.filters:
            transactions = f.filter(transactions)
        transactions = self._filter(transactions).order_by("datum", "idtra")
        for transaction in transactions:
            writer.writerow([
                transaction.naziv,
                transaction.datum,
                transaction.iznos,
                transaction.idval.naziv,
                transaction.racsa.naziv if transaction.racsa else None,
                transaction.racna.naziv if transaction.racna else None,
            ])
            cc = CurrencyConvertor()
            self.total += cc.convert(transaction.idval.idval, rsd, transaction.iznos, transaction.datum.strftime("%d.%m.%Y"))
        writer.writerow(["Ukupno:", str(self.total) + " rsd"])
        self.filters = []

    @abstractmethod
    def _filter(self, transactions):
        """
        Method for filtering by time
        + **Author**: Aleksandar Trajković 0071/2022
        """
        pass

class WholeHistoryBuilder(ReportBuilder):
    """
    Class for generating a transaction report with all user's transactions
    + **Author**: Aleksandar Trajković 0071/2022
    """
    def __init__(self, user):
        super().__init__(user)
        self.user = user

    def getFileName(self):
        return "report_whole_history.csv"

    def _filter(self, transactions):
        return transactions


class DateBuilder(ReportBuilder):
    """
    Class for generating a transaction report with transactions for a certain date
    + **Author**: Aleksandar Trajković 0071/2022
    """
    def __init__(self, user, date):
        super().__init__(user)
        self.user = user
        self.date = date

    def getFileName(self):
        return f"report_date_{self.date}.csv"

    def _filter(self, transactions):
        return transactions.filter(datum=self.date)

class MonthBuilder(ReportBuilder):
    """
    Class for generating a transaction report with transactions for a certain month
    + **Author**: Aleksandar Trajković 0071/2022
    """
    def __init__(self, user, month):
        super().__init__(user)
        self.user = user
        self.month = month

    def getFileName(self):
        return f"report_month_{self.month}.csv"

    def _filter(self, transactions):
        return transactions.filter(datum__month=self.month)

class YearBuilder(ReportBuilder):
    """
    Class for generating a transaction report with transactions for a certain year
    + **Author**: Aleksandar Trajković 0071/2022
    """
    def __init__(self, user, year):
        super().__init__(user)
        self.user = user
        self.year = year

    def getFileName(self):
        return f"report_year_{self.year}.csv"

    def _filter(self, transactions):
        return transactions.filter(datum__year=self.year)

class ReportFilter:
    """
    Interface for filtering transactions
    + **Author**: Aleksandar Trajković 0071/2022
    """
    @abstractmethod
    def filter(self, transactions):
        pass

class AccountFilter(ReportFilter):
    """
    Class for filtering transactions by account
    + **Author**: Aleksandar Trajković 0071/2022
    """
    def __init__(self, account):
        self.account = account

    def filter(self, transactions):
        return transactions.filter(
        (Q(tip=TipTransakcija.objects.get(naziv__iexact="prihod")) & Q(racna=self.account)) |
        (Q(tip=TipTransakcija.objects.get(naziv__iexact="rashod")) & Q(racsa=self.account)) |
        (Q(tip=TipTransakcija.objects.get(naziv__iexact="transfer")) & Q(racsa=self.account))
    )

class CategoryFilter(ReportFilter):
    """
    Class for filtering transactions by category
    + **Author**: Aleksandar Trajković 0071/2022
    """
    def __init__(self, category):
        self.category = category

    def filter(self, transactions):
        return transactions.filter(idkat = self.category)

class TypeFilter(ReportFilter):
    """
    Class for filtering transactions by transaction type
    + **Author**: Aleksandar Trajković 0071/2022
    """
    def __init__(self, type):
        self.type = type

    def filter(self, transactions):
        return transactions.filter(tip=self.type)

class CurrencyFilter(ReportFilter):
    """
    Class for filtering transactions by currency
    + **Author**: Aleksandar Trajković 0071/2022
    """
    def __init__(self, currency):
        self.currency = currency

    def filter(self, transactions):
        return transactions.filter(idval=self.currency)

class ReportGenerator:
    """
    Class for generating transaction reports
    + **Author**: Aleksandar Trajković 0071/2022
    """
    WHOLE_HISTORY = ("whole_history", "Cela istorija")
    DAY = ("day", "Dan")
    MONTH = ("month", "Mesec")
    YEAR = ("year", "Godina")

    def __init__(self, request, user):
        """
        Constructor for the report generator
        + **Parameters**:
            + *request* - the http request containing the filter parameters
            + *user* - the user for whom the report is being generated
        + **Author**: Aleksandar Trajković 0071/2022
        """
        self.request = request
        if request.POST.get("period").lower() == self.WHOLE_HISTORY[0]:
            self.builder = WholeHistoryBuilder(user)
        elif request.POST.get("period").lower() == self.DAY[0]:
            self.builder = DateBuilder(user, request.POST.get("date"))
        elif request.POST.get("period").lower() == self.MONTH[0]:
            self.builder = MonthBuilder(user, request.POST.get("month"))
        elif request.POST.get("period").lower() == self.YEAR[0]:
            self.builder = YearBuilder(user, request.POST.get("year"))
        else:
            self.builder = None

    def getResponse(self):
        """
        Method for the generating the report

        It creates the filters for the report builder and calls it's write method. Also
        handles exceptions.

        + **Returns**: An http response containing a csv file in case of success, a json reponse otherwise
        + **Author**: Aleksandar Trajković 0071/2022
        """
        if self.builder is None:
            return JsonResponse({"message": "Izabrali ste nevažeći period"}, status=400)

        if self.request.POST.get("category") not in [None, ""]:
            self.builder.filters.append(CategoryFilter(self.request.POST.get("category")))
        if self.request.POST.get("type") not in [None, ""]:
            self.builder.filters.append(TypeFilter(self.request.POST.get("type")))
        if self.request.POST.get("currency") not in [None, ""]:
            self.builder.filters.append(CurrencyFilter(self.request.POST.get("currency")))
        if self.request.POST.get("account") not in [None, ""]:
            self.builder.filters.append(AccountFilter(self.request.POST.get("account")))

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{self.builder.getFileName()}"'
        writer = csv.writer(response)
        try:
            self.builder.writeReport(writer)
            return response
        except Exception as e:
            return JsonResponse({"message": "Greška pri generisanju izveštaja: " + str(e)}, status=400)