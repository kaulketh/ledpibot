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

LOG = LOGGER.getChild(__name__)

flag = False
active_effect = None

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
    LOG.debug("Set effect stop flag to %s", flag)


def start_effect(func_name, request_id, bot):
    global active_effect
    function = dictionary_of_functions.get(func_name)
    if function is None:
        return None

    try:
        effect = LightFunction(function, WREATH, func_name, request_id, bot)
        # The forked effect reads its own copy of this flag.
        set_stop_flag(False)
        effect.start()
    except Exception:
        LOG.exception("Could not start effect %s", func_name)
        return None

    active_effect = effect
    LOGGER.history(func_name)
    return effect


def stop_effect(*, record_stop=True, notify=True) -> bool:
    global active_effect
    effect = active_effect
    try:
        set_stop_flag(True)
        if effect is not None:
            effect.stop()
            active_effect = None
    except Exception:
        LOG.exception("Could not stop effect")
        return False

    if record_stop:
        LOGGER.history(STOP)
    if effect is not None and notify:
        effect.notify_stopped()
    return True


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
