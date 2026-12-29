"""Deliver queued app notifications. Run it as a service on the server:

    python manage.py send_push --loop
"""

import time

from django.core.management.base import BaseCommand

from push import service


class Command(BaseCommand):
    help = "Send queued app notifications to parents, outside the quiet hours."

    def add_arguments(self, parser):
        parser.add_argument("--loop", action="store_true", help="Keep running, checking the queue every few seconds")
        parser.add_argument("--every", type=float, default=5.0, help="Seconds between checks with --loop")

    def handle(self, *args, **options):
        while True:
            sent = service.send_due()
            if sent or not options["loop"]:
                self.stdout.write(f"Sent {sent} notification(s).")
            if not options["loop"]:
                return
            time.sleep(options["every"])
