# Authors:
# Aleksandar Trajković 0071/2022
# Mihajlo Urošević 0244/2022

import requests as pyreq
from dal import autocomplete
from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.db import IntegrityError, models
from django.utils import timezone
from dotenv import load_dotenv
from django.db import models

class Valuta(models.Model):
    """
    Model for the table *Valuta*, representing a currency
    """
    idval = models.AutoField(
        db_column='idVal',
        primary_key=True,
        verbose_name='ID',
        help_text='Id of the currency',
    )
    naziv = models.CharField(
        max_length=3,
        verbose_name='Name',
        help_text='The three letter name of the currency',
    )

    def __str__(self):
        return self.naziv

    class Meta:
        managed = True
        db_table = 'Valuta'


class Kurs(models.Model):
    """
    Model for the table *Kurs*, representing the exchange rate of a currency
    """
    idkurs = models.AutoField(
        db_column='idKurs',
        primary_key=True,
        verbose_name='ID',
        help_text='Id of the exchange rate',
    )
    idval = models.ForeignKey(
        'Valuta',
        models.DO_NOTHING,
        db_column='idVal',
        verbose_name='Currency',
        help_text='The Valuta object, for which this is an exchange rate',
    )
    datum = models.DateField(
        verbose_name='Date',
        help_text='Date of the exchange rate'
    )
    kurs = models.FloatField(
        verbose_name='Exchange Rate',
        help_text='The exchange rate'
    )

    class Meta:
        managed = True
        db_table = 'Kurs'
        unique_together = (('idval', 'datum'),)


class Kategorija(models.Model):
    """
    Model for the table *Kategorija*, representing a transaction category
    """
    idkat = models.AutoField(
        db_column='idKat',
        primary_key=True,
        verbose_name='ID',
        help_text='Id of the transaction category',
    )
    naziv = models.CharField(
        max_length=45,
        unique=True,
        verbose_name='Name',
        help_text='Name of the transaction category',
    )

    class Meta:
        managed = True
        db_table = 'Kategorija'

    def __str__(self):
        return self.naziv

DEFAULT_CURRENCY = "RSD"
DEFAULT_START_SUM = 0

class Singleton(type):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]