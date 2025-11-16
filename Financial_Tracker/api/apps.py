# Authors:
# Aleksandar Trajković 0071/2022
# Mihajlo Urošević 0244/2022

from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'

    def ready(self):
        import sys
        if 'runserver' in sys.argv:
            from django.core.management import call_command
            from api.cron import update_deadlines

            try:
                print("Updating deadlines")
                update_deadlines()
                print("Deadlines updated")
            except Exception as e:
                print("Could not update deadlines: ", e)
            try:
                print("Setting up cron jobs")
                call_command('crontab', 'add')
                print("Cron jobs setup successfully")
            except Exception:
                print("Cron jobs setup failed")

