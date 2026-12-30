#!/usr/bin/python
# -*- coding: utf-8 -*-
# -----------------------------------------------------------
# effects.py
# created 08.03.2023
# Thomas Kaulke, kaulketh@gmail.com
# https://github.com/kaulketh
# taken over from NeoPixel library strandtest example
# origin by Tony DiCola
# -----------------------------------------------------------
import time
from colorsys import hsv_to_rgb
from math import cos, pi, sin, tau
from random import randint, sample

from rpi_ws281x import Adafruit_NeoPixel, Color

from control.wreath import wreath_setup
from functions.color import OwnColors
from logger import LOGGER

LOG = LOGGER.getChild(__name__)


def _ring_distance(first, second, circumference):
    offset = (first - second) % circumference
    return min(offset, circumference - offset)


class Effect:
    log = LOG
    spectrum = 255

    def __init__(self, fairy_lights: Adafruit_NeoPixel):
        self.__leds = fairy_lights
        wreath_setup(self.__leds)
        Effect.log.debug(
            f"Initialize instance of {self.__class__.__name__} {self}")

    @classmethod
    def __wheel(cls, pos):
        """
        color depends on position
        """
        if pos < 85:
            return Color(pos * 3, cls.spectrum - pos * 3, 0)
        elif pos < 170:
            pos -= 85
            return Color(cls.spectrum - pos * 3, 0, pos * 3)
        else:
            pos -= 170
            return Color(0, pos * 3, cls.spectrum - pos * 3)

    def clear(self):
        """
        Set color with RGB parts = 0 (zero)
        """
        for i in range(self.__leds.numPixels()):
            self.__leds.setPixelColor(i, OwnColors.color.OFF)
        self.__leds.show()

    def wipe(self, color, length: int = None, wait_ms=50):
        """
        Wipe color across display a pixel at a time.
        """
        num_leds = self.__leds.numPixels() if length is None else length
        for i in range(num_leds):
            self.__leds.setPixelColor(i, color)
            self.__leds.show()
            time.sleep(wait_ms / 1_000.0)

    def full_wipe(self, color, wait_ms=50):
        """
        Wipe color across display a pixel at a time.
        """
        self.wipe(color, wait_ms=wait_ms)

    def chaser(self, color, wait_ms=50, iterations=10):
        """
        Movie theater light style chaser animation.
        """
        for _ in range(iterations):
            for i in range(3):
                for led in range(0, self.__leds.numPixels(), 3):
                    self.__leds.setPixelColor(led + i, color)
                self.__leds.show()
                time.sleep(wait_ms / 1_000.0)
                for led in range(0, self.__leds.numPixels(), 3):
                    self.__leds.setPixelColor(led + i, 0)

    def rainbow(self, wait_ms=20, iterations=1):
        """
        Draw rainbow that fades across all pixels at once.
        """
        for j in range((Effect.spectrum + 1) * iterations):
            for i in range(self.__leds.numPixels()):
                self.__leds.setPixelColor(i, Effect.__wheel(
                    (i + j) & Effect.spectrum))
            self.__leds.show()
            time.sleep(wait_ms / 1_000.0)

    def rainbow_cycle(self, wait_ms=20, iterations=1):
        """
        Draw rainbow that uniformly distributes itself across all pixels.
        """
        for j in range((Effect.spectrum + 1) * iterations):
            for i in range(self.__leds.numPixels()):
                self.__leds.setPixelColor(
                    i, Effect.__wheel(
                        (int(i * (
                                Effect.spectrum + 1)
                             / self.__leds.numPixels()) + j)
                        & Effect.spectrum))
            self.__leds.show()
            time.sleep(wait_ms / 1_000.0)

    def rainbow_chaser(self, wait_ms=50, iterations=1):
        """
        Rainbow movie theater light style chaser animation.
        """
        for j in range((Effect.spectrum + 1) * iterations):
            for led in range(3):
                for i in range(0, self.__leds.numPixels(), 3):
                    self.__leds.setPixelColor(
                        i + led, Effect.__wheel((i + j) % Effect.spectrum))
                self.__leds.show()
                time.sleep(wait_ms / 1_000.0)
                for i in range(0, self.__leds.numPixels(), 3):
                    self.__leds.setPixelColor(i + led, 0)

    def wipe_second(self, color, pivot=0, back_again=True):
        """
        Wipes the color in exactly 1 second around the given position,
        whatever the length is and also only forward if desired.
        """
        wait_ms_a = ((1_000.0 // self.__leds.numPixels()) // 2) / 1_000.0
        wait_ms_b = (1_000.0 // self.__leds.numPixels()) / 1_000.0
        wait_ms = wait_ms_a if back_again else wait_ms_b
        for i in range(pivot + 1, self.__leds.numPixels() + pivot):
            if i >= self.__leds.numPixels():
                i -= self.__leds.numPixels()
            self.__leds.setPixelColor(i, color)
            self.__leds.show()
            time.sleep(wait_ms)
        if back_again:
            for i in range(self.__leds.numPixels() + pivot - 1, pivot, -1):
                if i >= self.__leds.numPixels():
                    i -= self.__leds.numPixels()
                self.__leds.setPixelColor(i, OwnColors.color.OFF)
                self.__leds.show()
                time.sleep(wait_ms)

    def aurora(self, wait_ms=35):
        """Blend two broad waves moving in opposite directions."""
        num_leds = self.__leds.numPixels()
        frames = 240
        for frame in range(frames):
            phase = tau * frame / frames
            for led in range(num_leds):
                angle = tau * led / num_leds
                teal = (0.5 + 0.5 * cos(angle - phase)) ** 2
                violet = (0.5 + 0.5 * cos(2 * angle + phase)) ** 2
                self.__leds.setPixelColor(
                    led, Color(round(85 * violet), round(130 * teal),
                               round(12 + 80 * teal + 100 * violet)))
            self.__leds.show()
            time.sleep(wait_ms / 1_000.0)

    def vivid_aurora(self, wait_ms=35):
        """Blend shifting hues into two counter-rotating bands of light."""
        num_leds = self.__leds.numPixels()
        frames = 480
        for frame in range(frames):
            cycle = frame / frames
            phase = tau * cycle
            for led in range(num_leds):
                angle = tau * led / num_leds
                broad_wave = (0.5 + 0.5 * cos(angle - 2 * phase)) ** 2
                narrow_wave = (0.5 + 0.5 * cos(2 * angle + 3 * phase)) ** 3
                hue = cycle + 0.12 * cos(angle + phase)
                broad_color = hsv_to_rgb(hue % 1, 0.92, broad_wave)
                narrow_color = hsv_to_rgb((hue + 0.28) % 1, 0.88, narrow_wave)
                rgb = (round(5 + 145 * broad + 100 * narrow)
                       for broad, narrow in zip(broad_color, narrow_color))
                self.__leds.setPixelColor(led, Color(*rgb))
            self.__leds.show()
            time.sleep(wait_ms / 1_000.0)

    def twin_comets(self, wait_ms=32):
        """Orbit a turquoise and a coral comet with fading tails."""
        self.__comets(((0, 160, 190), (200, 48, 25)), wait_ms)

    def triple_comets(self, wait_ms=32):
        """Orbit three evenly spaced turquoise, amber and violet comets."""
        self.__comets(((0, 160, 190), (210, 105, 8), (145, 30, 210)), wait_ms)

    def __comets(self, colors, wait_ms):
        num_leds = self.__leds.numPixels()
        frames_per_led = 3
        tail_length = max(1, num_leds / 5)
        spacing = num_leds / len(colors)
        for frame in range(num_leds * frames_per_led):
            head = frame / frames_per_led
            for led in range(num_leds):
                red = green = blue = 0
                for comet, (r, g, b) in enumerate(colors):
                    # Measure from one LED ahead of the head to fade in the edge.
                    offset = (head + comet * spacing + 1 - led) % num_leds
                    tail = (1 + tail_length - offset) / tail_length
                    glow = max(0, min(offset, tail)) ** 2
                    red += r * glow
                    green += g * glow
                    blue += b * glow
                self.__leds.setPixelColor(
                    led, Color(round(red), round(green), round(blue)))
            self.__leds.show()
            time.sleep(wait_ms / 1_000.0)

    def eclipse(self, wait_ms=35):
        """Sweep a soft-edged shadow around a warm amber ring."""
        num_leds = self.__leds.numPixels()
        frames_per_led = 4
        for frame in range(num_leds * frames_per_led):
            shadow = frame / frames_per_led
            for led in range(num_leds):
                distance = (led - shadow) % num_leds
                distance = min(distance, num_leds - distance)
                glow = min(1, max(0, (distance - 0.5) / 2))
                self.__leds.setPixelColor(
                    led, Color(round(105 * glow), round(38 * glow),
                               round(5 * glow)))
            self.__leds.show()
            time.sleep(wait_ms / 1_000.0)

    def neon_collision(self, wait_ms=30):
        """Send two lights in opposite directions and echo each collision."""
        num_leds = self.__leds.numPixels()
        half_ring = num_leds / 2
        frames_per_lap = 160
        frames_between_collisions = frames_per_lap // 2
        for frame in range(frames_per_lap):
            position = frame * num_leds / frames_per_lap
            collision_age = frame % frames_between_collisions
            impact = half_ring * (frame // frames_between_collisions)
            echo_radius = collision_age * num_leds / frames_per_lap * 1.8
            echo_strength = max(0, 1 - collision_age / 24) ** 2
            for led in range(num_leds):
                clockwise = abs((led - position + half_ring) % num_leds - half_ring)
                counterclockwise = abs((led + position + half_ring) % num_leds - half_ring)
                distance = abs((led - impact + half_ring) % num_leds - half_ring)
                cyan = max(0, 1 - clockwise / 2.5) ** 2
                pink = max(0, 1 - counterclockwise / 2.5) ** 2
                echo = max(0, 1 - abs(distance - echo_radius) / 1.5) * echo_strength
                self.__leds.setPixelColor(
                    led, Color(round(165 * pink + 70 * echo),
                               round(135 * cyan + 60 * echo),
                               round(105 * cyan + 70 * pink + 70 * echo)))
            self.__leds.show()
            time.sleep(wait_ms / 1_000.0)

    def fireflies(self, wait_ms=35):
        """Fade scattered green and amber lights in and out independently."""
        num_leds = self.__leds.numPixels()
        frames = 180
        flies = {
            led: (randint(0, frames - 65), randint(28, 65), index % 2)
            for index, led in enumerate(sample(range(num_leds), num_leds))
        }
        colors = ((55, 180, 8), (180, 72, 4))
        for frame in range(frames):
            for led, (start, duration, color_index) in flies.items():
                age = frame - start
                glow = sin(pi * age / duration) ** 4 if 0 < age < duration else 0
                self.__leds.setPixelColor(
                    led, Color(*(round(channel * glow) for channel in colors[color_index])))
            self.__leds.show()
            time.sleep(wait_ms / 1_000.0)

    def color_gear(self, wait_ms=35):
        """Rock six colored teeth back and forth while their hues rotate."""
        num_leds = self.__leds.numPixels()
        frames = 192
        for frame in range(frames):
            cycle = frame / frames
            rotation = 0.18 * sin(tau * cycle)
            for led in range(num_leds):
                position = led / num_leds - rotation
                tooth = (0.5 + 0.5 * cos(tau * 6 * position)) ** 3
                hue = (cycle + position) % 1
                rgb = hsv_to_rgb(hue, 0.92, 0.04 + 0.77 * tooth)
                self.__leds.setPixelColor(led, Color(*(round(255 * channel) for channel in rgb)))
            self.__leds.show()
            time.sleep(wait_ms / 1_000.0)

    def pinball(self, wait_ms=28):
        """Bounce a bright ball between four bumpers with lingering impacts."""
        num_leds = self.__leds.numPixels()
        bumpers = tuple(position * num_leds / 24 for position in (1, 8, 15, 21))
        route = (0, 1, 0, 3, 2, 3, 0)
        for start, target in zip(route, route[1:]):
            origin = bumpers[start]
            travel = (bumpers[target] - origin + num_leds / 2) % num_leds - num_leds / 2
            direction = 1 if travel > 0 else -1
            frames = max(1, round(3 * abs(travel)))
            for frame in range(frames):
                progress = frame / frames
                position = origin + travel * progress
                impact = (1 - progress) ** 4
                trail_strength = min(1, frame / 4, (frames - frame) / 4)
                for led in range(num_leds):
                    ball = max(0, 1 - _ring_distance(led, position, num_leds) / 1.4)
                    offset = (direction * (position - led)) % num_leds
                    trail = max(0, 1 - offset / 4) ** 2 * trail_strength
                    bumper = max(0, 1 - min(
                        _ring_distance(led, mark, num_leds) for mark in bumpers
                    ))
                    spark = impact * max(0, 1 - _ring_distance(led, origin, num_leds) / 2.5)
                    self.__leds.setPixelColor(
                        led, Color(round(165 * ball + 65 * spark),
                                   round(185 * ball + 35 * trail),
                                   round(130 * ball + 70 * trail + 25 * bumper)))
                self.__leds.show()
                time.sleep(wait_ms / 1_000.0)

    def supernova(self, wait_ms=32):
        """Pull light into a point, then send two shock fronts around the ring."""
        num_leds = self.__leds.numPixels()
        frames = 120
        for fraction, hue in ((0, 0.06), (1 / 3, 0.76), (2 / 3, 0.51)):
            center = fraction * num_leds
            for frame in range(frames):
                charge = min(1, frame / 40)
                expansion = max(0, (frame - 40) / (frames - 41))
                radius = num_leds / 2 * (1 - (1 - expansion) ** 2)
                for led in range(num_leds):
                    distance = _ring_distance(led, center, num_leds)
                    if frame < 40:
                        inward = (1 - charge) * num_leds / 2
                        glow = charge * max(0, 1 - abs(distance - inward) / 2)
                        color = hsv_to_rgb(hue, 0.85 - 0.55 * charge, 0.65 * glow)
                    else:
                        front = max(0, 1 - abs(distance - radius) / 2.5)
                        wake = max(0, 1 - abs(distance - 0.6 * radius) / 4)
                        fade = (1 - expansion) ** 2
                        intensity = fade * (0.65 * front + 0.25 * wake)
                        color = hsv_to_rgb((hue + 0.12 * expansion) % 1,
                                           0.3 + 0.65 * expansion, intensity)
                    self.__leds.setPixelColor(led, Color(*(round(255 * part) for part in color)))
                self.__leds.show()
                time.sleep(wait_ms / 1_000.0)

    def kaleidoscope(self, wait_ms=35):
        """Morph between three-, four- and sixfold mirrored patterns."""
        num_leds = self.__leds.numPixels()
        symmetries = (3, 4, 6, 3)
        frames_per_shape = 96
        frames = frames_per_shape * (len(symmetries) - 1)
        for frame in range(frames):
            shape, step = divmod(frame, frames_per_shape)
            blend = (1 - cos(pi * step / frames_per_shape)) / 2
            cycle = frame / frames
            for led in range(num_leds):
                angle = tau * (led / num_leds - cycle)
                first = cos(symmetries[shape] * angle)
                second = cos(symmetries[shape + 1] * angle)
                mirror = (1 - blend) * first + blend * second
                hue = (cycle + 0.24 * (1 + mirror)) % 1
                value = 0.1 + 0.78 * abs(mirror) ** 3
                color = hsv_to_rgb(hue, 0.9, value)
                self.__leds.setPixelColor(led, Color(*(round(255 * part) for part in color)))
            self.__leds.show()
            time.sleep(wait_ms / 1_000.0)


def clear(wreath):
    try:
        Effect(wreath).clear()
    except KeyboardInterrupt:
        Effect.log.warning("KeyboardInterrupt")
        exit()
    except Exception:
        Effect.log.exception("LED animation failed")
        exit()


def run_rainbow(wreath):
    while True:
        Effect(wreath).rainbow(iterations=1)


def run_rainbow_cycle(wreath):
    while True:
        Effect(wreath).rainbow_cycle(iterations=1)


def run_rainbow_chaser(wreath):
    while True:
        Effect(wreath).rainbow_chaser(iterations=1)


def run_theater(wreath):
    while True:
        Effect(wreath).full_wipe(OwnColors.color.RED)
        Effect(wreath).full_wipe(OwnColors.color.GREEN)
        Effect(wreath).full_wipe(OwnColors.color.BLUE)
        Effect(wreath).full_wipe(OwnColors.color.WHITE)
        Effect(wreath).chaser(OwnColors.color.WHITE)
        Effect(wreath).chaser(OwnColors.color.BLUE)
        Effect(wreath).chaser(OwnColors.color.GREEN)
        Effect(wreath).chaser(OwnColors.color.RED)


def run_aurora(wreath):
    while True:
        Effect(wreath).aurora()


def run_twin_comets(wreath):
    while True:
        Effect(wreath).twin_comets()


def run_vivid_aurora(wreath):
    while True:
        Effect(wreath).vivid_aurora()


def run_triple_comets(wreath):
    while True:
        Effect(wreath).triple_comets()


def run_eclipse(wreath):
    while True:
        Effect(wreath).eclipse()


def run_neon_collision(wreath):
    while True:
        Effect(wreath).neon_collision()


def run_fireflies(wreath):
    while True:
        Effect(wreath).fireflies()


def run_color_gear(wreath):
    while True:
        Effect(wreath).color_gear()


def run_pinball(wreath):
    while True:
        Effect(wreath).pinball()


def run_supernova(wreath):
    while True:
        Effect(wreath).supernova()


def run_kaleidoscope(wreath):
    while True:
        Effect(wreath).kaleidoscope()


def wipe_second(wreath, color, pivot, back_again=True):
    try:
        Effect(wreath).wipe_second(color, pivot, back_again)
    except KeyboardInterrupt:
        Effect.log.warning("KeyboardInterrupt")
        exit()
    except Exception:
        Effect.log.exception("LED animation failed")
        exit()


if __name__ == '__main__':
    pass
