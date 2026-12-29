#!/usr/bin/python3
# -*- coding: utf-8 -*-

__author__ = "Thomas Kaulke"
__email__ = "kaulketh@gmail.com"
__maintainer__ = "Thomas Kaulke"
__status__ = "Production"

from functions import dictionary_of_functions, STOP
from functions.effects import clear
from logger import LOGGER
from .light import LightFunction
from .wreath import WREATH, wreath_setup

ERROR = "Any error occurred: "
flag = False

clear(WREATH)


def stopped():
    global flag
    return flag


def set_stop_flag(new_flag):
    """
    Set a global stop flag for stopping while loops.

    :type new_flag: bool
    """
    global flag
    flag = new_flag
    LOGGER.debug(flag)


def run_thread(func_name, request_id, bot):
    try:
        f = dictionary_of_functions.get(func_name)
        if f is None:
            return None
        LOGGER.debug(f"Init thread for function: {f}")
        t = LightFunction(
            function=f,
            wreath=WREATH,
            name=func_name,
            request_id=request_id,
            bot=bot)
        t.start()
        LOGGER.history(func_name)
        set_stop_flag(False)
        return t
    except Exception as e:
        LOGGER.error(f"{ERROR}{e}")


def stop_threads(*, record_stop=True) -> bool:
    try:
        for t in LightFunction.threads:
            if t is not None and t.is_running:
                t.stop()
        set_stop_flag(True)
        if record_stop:
            LOGGER.history(STOP)
    except Exception as e:
        LOGGER.error(f"{ERROR}{e}")
        set_stop_flag(False)

    return flag


def off():
    clear(WREATH)


def _pass():
    pass


peripheral_functions = {0: _pass,
                        1: _pass,
                        2: _pass,
                        3: off}
"""dictionary of peripheral functions:\n
0 - pass,\n 
1 - pass,\n 
2 - pass,\n 
3 - to turn off all LEDs"""
