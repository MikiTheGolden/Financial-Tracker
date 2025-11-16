# Author: Aleksandar Trajković 0071/2022

import os
from datetime import datetime

import requests as pyreq
from django.db import IntegrityError
from dotenv import load_dotenv

from api.models import Singleton, Kurs, Valuta, DEFAULT_CURRENCY

load_dotenv() # Load environmental variables

class CurrencyConvertor(metaclass=Singleton):
    """
    Class used for currency exchange
    + **Author**: Aleksandar Trajković 0071/2022
    """

    def get_exchange_rate(self, currency_id, date):
        """
        Method used for fetching the exchange rate compared to rsd for a specific date

        The method first tries to see if the exchange rate exists in the database. If it does
        it fetches it from there, otherwise it makes an api call to get the rates from NBS. If
        this fails for some reason, it returns None. If the api call is successful, it inserts
        exchange rates for all the available currencies.

        + **Parameters**:
            + *currency_id* - the id of the currency
            + *date* - the date for which to fetch the exchange rate in the format dd.MM.yyyy
        + **Returns**: The exchange rate for the currency if it can be fetched, otherwise None
        + **Author**: Aleksandar Trajković 0071/2022
        """

        iso_date = datetime.strptime(date, "%d.%m.%Y").date()
        try:
            return float(Kurs.objects.get(idval=currency_id, datum=iso_date).kurs)
        except Kurs.DoesNotExist:
            try:
                data = self.get_exchange_rate_json(date)
                if data is None:
                    return None

                if data.get("status") != "ok":
                    return None

                rates = data.get("result")
                for currency_name, rate in rates.items():
                    if currency_name == "date":
                        continue
                    try:
                        currency = Valuta.objects.get(naziv=currency_name.upper())
                        Kurs.objects.create(idval=currency, kurs=rate.get("sre"), datum=iso_date)
                    except (Valuta.DoesNotExist, IntegrityError) as e:
                        continue

                currency = Valuta.objects.get(naziv=DEFAULT_CURRENCY)
                Kurs.objects.create(idval=currency, kurs=1, datum=iso_date)

                return float(Kurs.objects.get(idval=currency_id, datum=iso_date).kurs)

            except Exception as e:
                print(e)
                return None

    def get_exchange_rate_json(self, date):
        """
        Method used for getting the rates from NBS

        The method first tries to see if the exchange rate exists in the database. If it does
        it fetches it from there, otherwise it makes an api call to get the rates from NBS. If
        this fails for some reason, it returns None.

        + **Parameters**:
            + *date* - the date for which to fetch the exchange rates in the format dd.MM.yyyy
        + **Returns**: If the call is successful, a list of all exchange rates available for the specified date, otherwise None
        + **Author**: Aleksandar Trajković 0071/2022
        """
        iso_date = datetime.strptime(date, "%d.%m.%Y").date()
        # Prevent repeated api calls
        if Kurs.objects.filter(datum=iso_date).exists():
            return None

        api_key = os.getenv("CURRENCY_EXCHANGE_API_KEY")
        url = f"https://api.kursna-lista.info/{api_key}/kl_na_dan/{date}/json"
        headers = {"Accept": "application/json"}
        try:
            response = pyreq.get(url, headers=headers, timeout=5)
            return response.json()
        except pyreq.exceptions.Timeout:
            return None

    def convert(self, from_currency, to_currency, amount, date):
        """
        Facade for converting the amount from one currency to another

        + **Parameters**:
            + *from_currency* - id of the currency to convert from
            + *to_currency* - id of the currency to convert to
            + *amount* - amount to convert
            + *date* - date for the exchange rate in the format dd.MM.yyyy
        + **Returns**: The exchanged amount if the conversion is successful, otherwise None
        + **Author**: Aleksandar Trajković 0071/2022
        """
        if from_currency == to_currency:
            return float(amount)
        rate_from = self.get_exchange_rate(from_currency, date)
        rate_to = self.get_exchange_rate(to_currency, date)
        if rate_from is None or rate_to is None:
            return None
        rate = rate_from / rate_to
        return rate * float(amount)