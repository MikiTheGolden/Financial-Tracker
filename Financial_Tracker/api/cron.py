# Author: Aleksandar Trajković 0071/2022
from datetime import datetime
from pathlib import Path

from Financial_Tracker import settings
from webapp.models import Pretplata, Dugovanje


def update_deadlines():
    """
    Cron job that creates due subscription payments, if their last deadline expired

    This cron job runs every day at 1am and on server start. For all active subscriptions, it checks if
    the most recent deadline has expired and if it has it creates a new deadline.

    + **Author**: Aleksandar Trajković 0071/2022
    """
    log_file = Path(settings.BASE_DIR) / "log" / "cron_log.txt"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with open(log_file, "a") as f:
        f.write(f"[{datetime.now()}]: Starting deadline updates.\n")
        today = datetime.today().date()
        active_subs = Pretplata.objects.filter(cena__gte=0)
        for sub in active_subs:
            if sub.current_deadline.datum < today:
                Dugovanje.objects.create(idpre=sub, cena=sub.cena, datum=sub.next_deadline(), rbr=sub.next_num())