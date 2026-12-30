#!/usr/bin/python3
# -*- coding: utf-8 -*-

__author__ = "Thomas Kaulke"
__email__ = "kaulketh@gmail.com"
__maintainer__ = "Thomas Kaulke"
__status__ = "Production"

from config import commands, kb_animations, kb_clocks, kb_colors, \
    kb_ring_effects, kb_specials
from logger import LOGGER
from .advent import run_advent
from .candles import run_candles
from .clocks import \
    run_clock1, run_clock2, run_clock3, \
    run_clock4, run_clock5, run_clock6, run_clock7, run_clock8, run_clock9
from .color import OwnColors
from .colorant import run_blue, run_demo, run_demo2, run_green, run_orange, \
    run_red, run_stroboscope, run_violet, run_white, run_yellow
from .effects import run_aurora, run_color_gear, run_eclipse, run_fireflies, \
    run_kaleidoscope, run_neon_collision, run_pinball, run_rainbow, \
    run_rainbow_chaser, run_rainbow_cycle, run_supernova, run_theater, \
    run_triple_comets, run_twin_comets, run_vivid_aurora

LOG = LOGGER.getChild(__name__)

STOP = commands[0]
START = commands[1]


def assigned():
    try:
        """
        Ensure right order of functions, 
        depends on the command order 
        in config/contents.yaml
        """
        dic = {}
        funcs = [None, None,
                 # Indices 0, 1 and 25 have no effect handler.
                 run_advent, run_candles, run_clock1, run_clock2,
                 run_rainbow_cycle, run_theater, run_red, run_blue,
                 run_green, run_yellow, run_orange, run_white, run_violet,
                 run_demo, run_stroboscope, run_clock3, run_clock4,
                 run_clock5, run_demo2, run_clock6, run_clock7,
                 run_rainbow, run_rainbow_chaser,
                 None, run_aurora, run_twin_comets, run_eclipse,
                 run_vivid_aurora, run_triple_comets,
                 run_neon_collision, run_fireflies, run_color_gear,
                 run_pinball, run_supernova, run_kaleidoscope,
                 run_clock8, run_clock9,
                 # Descriptive clock buttons and the numbered commands share handlers.
                 run_clock1, run_clock2, run_clock3, run_clock4,
                 run_clock5, run_clock6, run_clock7]

        groups = {
            kb_ring_effects: (26, 29, 27, 30, 28, 31, 32, 33, 34, 35, 36),
            kb_animations: (15, 20, 6, 23, 7, 24),
            kb_specials: (2, 3, 16),
            kb_clocks: (39, 40, 41, 42, 43, 44, 45, 37, 38),
            kb_colors: (8, 9, 10, 13, 11, 12, 14),
        }

        for i in range(len(commands)):
            f = funcs[i]
            dic[commands[i]] = f
            LOG.debug(f"setup animation/effect[{i:02d}] {commands[i]}: {f}")
        return dic, groups
    except Exception:
        LOG.exception("Could not register LED effects")


dictionary_of_functions, menu_groups = assigned()
