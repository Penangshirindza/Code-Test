import datetime
import logging

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from recon import generate_monthly_recon, save_recon_report

logger = logging.getLogger(__name__)


def run_previous_month_recon():
    """Generate and save the recon report for the month that just ended."""
    today = datetime.date.today()
    first_of_this_month = today.replace(day=1)
    last_month_end = first_of_this_month - datetime.timedelta(days=1)
    year, month = last_month_end.year, last_month_end.month

    report = generate_monthly_recon(year, month)
    save_recon_report(year, month, report, generated_by="auto")
    logger.info(
        "Auto recon generated for %04d-%02d: %d/%d records flagged",
        year,
        month,
        report["flagged_count"],
        report["total_trips"],
    )
    return report


def start_scheduler():
    """Start a background scheduler that runs the monthly recon automatically.

    Fires on the 1st of every month at 03:00, reconciling the month that
    just ended.
    """
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        run_previous_month_recon,
        trigger=CronTrigger(day=1, hour=3, minute=0),
        id="monthly_recon",
        replace_existing=True,
    )
    scheduler.start()
    return scheduler
