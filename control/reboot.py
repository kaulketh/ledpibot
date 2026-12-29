#!/usr/bin/python3
# -*- coding: utf-8 -*-

__author__ = "Thomas Kaulke"
__email__ = "kaulketh@gmail.com"
__maintainer__ = "Thomas Kaulke"
__status__ = "Production"

import datetime
import time
from threading import Thread

# noinspection PyUnresolvedReferences
from config import m_rebooted
from control.service import reboot_device
from logger import LOGGER

LOG = LOGGER.getChild(__name__)


class AutoReboot(Thread):
    def __init__(self, reboot_time: str, bot):
        super().__init__(name="Auto Reboot", daemon=True)
        self.__reboot_time = datetime.datetime.strptime(reboot_time, "%H:%M").time()
        self.__bot = bot

    @property
    def scheduled_time(self) -> str:
        return self.__reboot_time.strftime("%H:%M")

    def run(self):
        now = datetime.datetime.now()
        next_reboot = datetime.datetime.combine(now.date(), self.__reboot_time)
        if next_reboot <= now:
            next_reboot += datetime.timedelta(days=1)
        LOG.info("Auto reboot scheduled for %s (local time)", next_reboot)

        while True:
            remaining = (next_reboot - datetime.datetime.now()).total_seconds()
            if remaining > 0:
                time.sleep(min(remaining, 30))
                continue

            if reboot_device(self.name):
                try:
                    self.__bot.external_request(msg=f"{self.name}\n{m_rebooted}",
                                                bot=self.__bot)
                except Exception as exc:
                    LOG.warning("Could not send reboot notification (%s)",
                                   type(exc).__name__)
            next_reboot = datetime.datetime.combine(
                datetime.date.today() + datetime.timedelta(days=1),
                self.__reboot_time)
