#!/usr/bin/python3
# -*- coding: utf-8 -*-

__author__ = "Thomas Kaulke"
__email__ = "kaulketh@gmail.com"
__maintainer__ = "Thomas Kaulke"
__status__ = "Production"

from multiprocessing import get_context

# noinspection PyUnresolvedReferences
from config import led_brightness, m_stop_f
from functions.effects import Effect
from logger import LOGGER

LOG = LOGGER.getChild(__name__)


class LightFunction:
    def __init__(self, function, wreath, name, request_id, bot):
        self.__wreath = wreath
        self.__name = name
        self.__chat_id = request_id
        self.__bot = bot
        # The initialized Raspberry Pi LED driver must be inherited.
        self.__process = get_context("fork").Process(
            target=function, name=name, args=(wreath,))

    def start(self):
        LOG.info("Starting effect %s", self.__name)
        self.__process.start()

    def stop(self):
        if self.__process.is_alive():
            self.__process.terminate()
        self.__process.join()
        Effect(self.__wreath).clear()
        self.__wreath.setBrightness(led_brightness)
        self.__process.close()

    def notify_stopped(self):
        try:
            self.__bot.external_request(m_stop_f.format(self.__name),
                                        reply_markup=None,
                                        chat_id=self.__chat_id, bot=self.__bot)
        except Exception as exc:
            LOG.warning("Could not send effect stop notification (%s)",
                           type(exc).__name__)


if __name__ == '__main__':
    pass
