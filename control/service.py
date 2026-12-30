#!/usr/bin/python3
# -*- coding: utf-8 -*-

__author__ = "Thomas Kaulke"
__email__ = "kaulketh@gmail.com"
__maintainer__ = "Thomas Kaulke"
__status__ = "Production"

import shlex
import subprocess

from logger import LOGGER

LOG = LOGGER.getChild(__name__)

GITHUB_API_URL = "https://api.github.com/repos/kaulketh/ledpibot"
GITHUB_REPO_URL = "https://github.com/kaulketh/ledpibot/commit/"
NAME = "Service"
SYSTEMD = "ledpibot.service"

HELP_TEXT: str = """*LED Wreath Help*

*Quick start*
1. Send /start to open the effect menu.
2. Tap a category, then choose an effect.
3. Tap *Menu* to browse while the effect runs.
   Tap *Stop* or send /stop to end the effect.

Choosing another effect replaces the current one.
Opening /start, /help, /service or /Info stops the effect and cancels any pending restart.

*Daily animation pause*
If enabled, the schedule turns the LEDs off at the configured stop time and starts the paused effect again at the configured start time. Both times use the Raspberry Pi's local clock.
During the pause, tap *Menu* to browse. Tap *Stop* or send /stop to cancel the automatic restart.
To set the times, edit `animation_schedule` in `config/settings.yaml` and restart the bot.

*Ring Effects*
• *Aurora* — slow turquoise and violet waves
• *Vivid Aurora* — two drifting, color-changing bands
• *Twin Comets* — two opposite comets with fading trails
• *Triple Comets* — three evenly spaced comets with fading trails
• *Eclipse* — a soft shadow circles an amber ring
• *Neon Collision* — cyan and pink lights collide and send out ripples
• *Fireflies* — green and amber lights fade in and out across the ring
• *Color Gear* — six colored teeth rock back and forth
• *Pinball* — a ball of light ricochets between four bumpers
• *Supernova* — light gathers and bursts into waves of color
• *Kaleidoscope* — rotating patterns morph between three, four and six repeats

*Animations*
• *Colors* — switches between solid colors
• *Colors 2* — fades between solid colors
• *Rainbow* — a rainbow rotates around the ring
• *Rainbow 2* — rainbow colors fade across the LEDs
• *Theater* — colorful wipes and chases
• *Theater 2* — a rainbow chase

*Special Effects*
• *Advent* — candle calendar with red Advent Sundays.
  Before November 27, an orange light circles the ring.
• *Candles* — flickering candlelight on every LED
• *Strobe* — rapid white flashes

*Clocks*
• *Three Hands* (Clock 1) — red hours, blue minutes, yellow seconds
• *Minute Wave* (Clock 2) — red hours, blue minutes with a blue sweep
• *Seconds Arc* (Clock 3) — red hours, blue minutes, green seconds arc
• *Color Layers* (Clock 4) — overlapping color gradients for all three hands
• *Light Pendulum* (Clock 5) — red hours, blue minutes, yellow pendulum
• *Lagoon* (Clock 6) — green minutes and blue hours in gradients
• *Split Dial* (Clock 7) — white minutes on the right, blue-green hours on the left
• *Orbit Clock* — amber hours on a 24-hour dial, cyan minutes and a violet seconds comet
• *Bead Clock* — four groups read clockwise as HH:MM. White counts as five, amber or cyan as one.

*Solid Colors*
Set the whole ring to red, blue, green, white, yellow, orange or violet.

*Service commands*
• /service — show the service menu
• /Info — show the version and system status
• /Update — update from GitHub (master) and reboot
• /Restart — restart the bot service
• /Reboot — reboot the device
• /help — show this guide"""


class Service:
    c_prefix = "- "
    c_info = "/Info"
    c_reboot = "/Reboot"
    c_restart = "/Restart"
    c_update = "/Update"
    c_help = "/Help"

    def __init__(self, command: str = None, log_msg: str = None):
        self.__logger = LOG
        self.__log_msg = log_msg
        self.__command = command
        self.__help_txt = HELP_TEXT
        self.__menu_header = f"*{NAME}*:"
        self.__menu_dictionary = {
            0: self.c_reboot,
            1: self.c_restart,
            2: self.c_info,
            3: self.c_update,
            4: self.c_help
        }

        self.__new_line = "\n"
        self.__empty = ""
        self.__logger.debug(
            f"Initialize instance of {self.__class__.__name__} {self}")

    def execute_os_command(self):
        if self.__command is not None:
            try:
                if self.__log_msg is not None:
                    self.__logger.info("%s [%s]", self.__log_msg, self.__command)
                else:
                    self.__logger.info(self.__command)
                subprocess.run(shlex.split(self.__command), check=True,
                               capture_output=True, text=True)
                return True
            except subprocess.CalledProcessError as e:
                self.__logger.error("%s failed (exit %s): %s", self.__command,
                                    e.returncode, e.stderr.strip())
            except OSError:
                self.__logger.exception("Could not run %s", self.__command)
            return False
        else:
            raise Exception("No executable command found!")

    @property
    def menu(self):
        try:
            m = f"{self.__menu_header}{self.__new_line}"
            for key in self.__menu_dictionary.keys():
                line = f"{self.c_prefix}" \
                       f"{self.__menu_dictionary.get(key)}" \
                       f"{self.__new_line}"
                m += line
                self.__logger.debug(
                    f"add command entry: {line.replace(self.__new_line, self.__empty)}")
            return m
        except Exception:
            self.__logger.exception("Could not build the service menu")

    @property
    def help_text(self):
        return self.__help_txt

    @property
    def system_info(self):
        try:
            host = subprocess.check_output("hostname", shell=True).upper()
            ip = "IP :  " + str(
                subprocess.check_output("hostname -I | cut -d\' \' -f1",
                                        shell=True))
            m = subprocess.check_output(
                "free -m | awk 'NR==2{printf \""
                "Memory :  %s / %s MB (%.0f%%)\", $3,$2,$3*100/$2 }'",
                shell=True)
            d = subprocess.check_output(
                "df -h | awk '$NF==\"/\"{printf \""
                "Disk :  %d / %d GB (%s)\", $3,$2,$5}'",
                shell=True)
            c = subprocess.check_output(
                "top - bn1 | grep \"Cpu(s)\""
                " | sed \"s/.*, *\\([0-9.]*\\)%* id.*/\\1/\" | "
                "awk '{print \"CPU Load :  \"100 - $1\"%\"}'", shell=True)
            return f"{host} " \
                   f"{self.__latest_release()} " \
                   f"({self.__latest_commit()}){self.__new_line}" \
                   f"{ip}{self.__new_line}" \
                   f"{m}{self.__new_line}" \
                   f"{d}{self.__new_line}" \
                   f"{c}" \
                .replace("b'", "").replace("'", "").replace("\\n", "")
        except Exception:
            self.__logger.exception("Could not collect system information")

    @staticmethod
    def __latest_commit():
        commit = f"curl -s {GITHUB_API_URL}/commits/master --insecure "
        latest_com = f"{subprocess.check_output(commit, shell=True)[12:46]}" \
                     f"".replace("b'", "").replace("'", "").replace("\\n", "")
        commit_url_text = f"[{latest_com[0:7]}]" \
                          f"({GITHUB_REPO_URL}" \
                          f"{latest_com})"
        return commit_url_text

    @staticmethod
    def __latest_release():
        release = f"curl -s {GITHUB_API_URL}/releases/latest --insecure |" \
                  " grep -Po '\"tag_name\": \"\\K.*?(?=\")'"
        return f"{subprocess.check_output(release, shell=True)}" \
            .replace("b'", "").replace("'", "").replace("\\n", "")


def reboot_device(log_msg: str = None):
    return Service("sudo -n reboot", log_msg).execute_os_command()


def restart_service(log_msg: str = None):
    return Service(f"sudo -n systemctl restart {SYSTEMD}",
                   log_msg).execute_os_command()


def system_info():
    return Service().system_info


def get_help_text():
    return Service().help_text


def service_menu():
    return Service().menu


menu = service_menu()

if __name__ == '__main__':
    pass
