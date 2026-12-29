#!/usr/bin/python3
# -*- coding: utf-8 -*-

__author__ = "Thomas Kaulke"
__email__ = "kaulketh@gmail.com"
__maintainer__ = "Thomas Kaulke"
__status__ = "Production"

import signal
import time

import telepot
from telepot.loop import MessageLoop
from telepot.namedtuple import KeyboardButton, ReplyKeyboardMarkup, \
    ReplyKeyboardRemove

# noinspection PyUnresolvedReferences
from config import auto_reboot, auto_reboot_time, ID_CHAT_THK, \
    running, TOKEN_TELEGRAM_BOT, commands, m_not_allowed, m_pls_select, \
    m_rebooted, m_restarted, m_started, m_stopped, m_updated, m_wrong_id, \
    auto_start, auto_reboot_msg, auto_start_msg, kb_menu
from control import start_effect, service, stop_effect, peripheral_functions
from control.reboot import AutoReboot
from control.update import update_bot
from functions import dictionary_of_functions, menu_groups, STOP, START
from logger import LOGGER, HISTORY_FILES

LOG = LOGGER.getChild(__name__)

admins = [ID_CHAT_THK]


class TelepotBot:
    """ Bot class using telepot framework
        (https://telepot.readthedocs.io),
        Python >= 3
    """

    def __init__(self, t, ids):
        """
        :param t: bot token
        :param ids: allowed chat ids

        :type t: str
        :type ids: list of int
        """
        self.__log = LOG
        self.__log.debug(
            f"Initialize instance of {self.__class__.__name__} {self}")
        self.__token = t
        self.__admins = ids
        self.__bot = telepot.Bot(self.__token)

        # keyboards and buttons arrangement (refer config)
        self.__rm_kb = ReplyKeyboardRemove()
        categories = list(menu_groups)
        self.__kbm = self.__keyboard(categories[:3], [*categories[3:], STOP])
        self.__category_keyboards = {}
        for category, indices in menu_groups.items():
            buttons = [commands[i] for i in indices]
            buttons.append(kb_menu)
            split = (len(buttons) + 1) // 2 if len(buttons) > 4 else len(buttons)
            rows = [buttons[:split], buttons[split:]]
            self.__category_keyboards[category] = self.__keyboard(
                *(row for row in rows if row)
            )
        self.__log.debug(f"Done, keyboards and buttons built.")

    @property
    def kb_stop(self):
        self.__log.debug("Init Stop keyboard")
        return self.__keyboard([STOP, kb_menu])

    @classmethod
    def external_request(cls, msg, chat_id=None, reply_markup=None, bot=None):
        if chat_id is None:
            for admin in bot.__admins:
                bot.__send(admin, text=msg, reply_markup=reply_markup)
        else:
            bot.__send(ch_id=chat_id, text=msg, reply_markup=reply_markup)

    @staticmethod
    def __keyboard(*rows):
        return ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text=text) for text in row] for row in rows],
            resize_keyboard=True,
        )

    def __send(self, ch_id, text, reply_markup, parse_mode='Markdown'):
        self.__bot.sendMessage(ch_id, text, reply_markup=reply_markup,
                               parse_mode=parse_mode)
        self.__log.debug("Telegram reply sent")

    def __startup_notice(self, ch_id, text, reply_markup):
        try:
            self.__send(ch_id, text, reply_markup=reply_markup)
        except Exception as exc:
            self.__log.warning("Could not send startup notification (%s)",
                               type(exc).__name__)

    # noinspection PyMethodMayBeStatic
    def __user(self, msg):
        user_id = msg['from']['id']
        first_name = msg['from']['first_name']
        last_name = msg['from']['last_name']
        username = msg['from']['username'] if (
                'username' in msg['from'].keys()) else "'user name unknown'"
        return user_id, username, first_name, last_name

    def __reply_wrong_id(self, ch_id, msg):
        self.__log.warning("Rejected Telegram message from unauthorized chat")
        try:
            uid, nick, first, last = self.__user(msg)
            self.__send(ch_id, m_wrong_id.format(uid, nick, first, last),
                        reply_markup=self.__rm_kb)
        except Exception as exc:
            self.__log.warning("Could not send access rejection (%s)",
                               type(exc).__name__)

    def __reply_wrong_content(self, ch_id):
        self.__log.warning("Rejected unsupported Telegram input")
        self.__send(ch_id, m_not_allowed, parse_mode='MarkdownV2',
                    reply_markup=None)

    def __handle(self, msg):
        content_type, _, chat_id = telepot.glance(msg)
        command = msg.get('text', '')
        self.__log.debug("Received Telegram message of type %s", content_type)

        # helper
        def respond(txt):
            self.__send(chat_id, txt, reply_markup=self.__rm_kb)

        def selection_ok(selection) -> bool:
            return command == selection and stop_effect()

        def request_selection():
            self.__send(chat_id, m_pls_select.format(self.__user(msg)[2]),
                        reply_markup=self.__kbm)
            return None

        sos = (command.startswith(STOP) or
               command.startswith(STOP.lower()) or
               command.startswith(START) or
               command.startswith(START.lower()))

        # check user
        if chat_id not in self.__admins:
            self.__reply_wrong_id(chat_id, msg)
            uid, nick, first, last = self.__user(msg)
            text = msg.get('text', content_type)
            m = f"{text} -> {chat_id}, {uid} {nick}, {first} {last}"
            self.external_request(msg=m, chat_id=ID_CHAT_THK, bot=self)
            return None

        # check content
        if content_type == 'text':
            self.__log.debug("Processing Telegram text input")
            # Bot menu respectively Telegram-in-app-commands
            if selection_ok("/start"):
                request_selection()
            elif selection_ok("/stop"):
                respond(m_stopped)
            elif selection_ok('/' + service.NAME.lower()):
                respond(service.menu)
            elif command.lower() == service.Service.c_reboot.lower():
                if service.reboot_device():
                    respond(m_rebooted)
                else:
                    respond("Reboot failed. Check the service log.")
            elif command.lower() == service.Service.c_restart.lower():
                if service.restart_service():
                    respond(m_restarted)
                else:
                    respond("Service restart failed. Check the service log.")
            elif selection_ok(service.Service.c_info):
                info = service.system_info()
                respond(info)
            elif command.lower() == service.Service.c_update.lower():
                if stop_effect(record_stop=False):
                    respond(m_updated)
                    update_bot(m_updated)
            elif command in (service.Service.c_help, service.Service.c_help.lower()):
                if stop_effect():
                    respond(service.get_help_text())
            elif command == kb_menu:
                request_selection()
            elif command in self.__category_keyboards:
                self.__send(chat_id, command,
                            reply_markup=self.__category_keyboards[command])
            # start or stop w/o leading '/'
            elif sos:
                if stop_effect():
                    request_selection()
            # all other commands
            elif command in commands:
                is_effect = dictionary_of_functions.get(command) is not None
                if stop_effect(record_stop=not is_effect):
                    if not is_effect or start_effect(command, chat_id, self) is not None:
                        self.__send(chat_id, text=command,
                                    reply_markup=self.kb_stop)
            else:
                # wrong command
                self.__reply_wrong_content(chat_id)
        else:
            # wrong type
            self.__reply_wrong_content(chat_id)
        return None

    def __autoreboot_control(self, restored: bool):
        if auto_reboot:
            try:
                scheduler = AutoReboot(reboot_time=auto_reboot_time, bot=self)
            except (TypeError, ValueError):
                self.__log.error("Invalid auto_reboot_time %r. Expected HH:MM.",
                                 auto_reboot_time)
                return
            scheduler.start()

            markup = self.__rm_kb
            if auto_start:
                markup = self.kb_stop if restored else self.__kbm
            for a in self.__admins:
                self.__startup_notice(a, f"{auto_reboot_msg} "
                                         f"{scheduler.scheduled_time} (local time)",
                                      reply_markup=markup)

    def __history_control(self) -> bool:
        if not auto_start:
            return False

        cmd = ""
        for path in HISTORY_FILES:
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    for line in reversed(f.readlines()):
                        fields = line.rstrip().split(maxsplit=4)
                        if len(fields) == 5 and fields[3] == "HISTORY":
                            cmd = fields[4]
                            break
            except FileNotFoundError:
                continue
            except OSError:
                self.__log.exception("Could not read effect history from %s", path)
                continue
            if cmd:
                break

        restored = False
        if dictionary_of_functions.get(cmd) is not None:
            restored = start_effect(cmd, ID_CHAT_THK, self) is not None

        if restored:
            message = f"{auto_start_msg} {cmd}"
            markup = self.kb_stop
        else:
            prompt = m_pls_select.replace(',', '').replace(' {0}', '')
            message = f"{auto_start_msg} ----\n{prompt}"
            markup = self.__kbm
        self.__log.info(message)
        for a in self.__admins:
            self.__startup_notice(a, message, reply_markup=markup)
        return restored

    def start(self):
        # welcome and run
        self.__log.debug(running)
        for a in self.__admins:
            self.__startup_notice(a, m_started, reply_markup=self.__rm_kb)

        # TODO: implement considering of translation of
        #  stored command after language change
        #  e.g. search key of value/stored string and gather
        #  translations with this key, depending of set language
        #  and execute/set command text

        # autostart last stored function
        restored = self.__history_control()

        # auto reboot check and initializing
        self.__autoreboot_control(restored)
        MessageLoop(self.__bot, {'chat': self.__handle}).run_as_thread()

        # main loop
        backoff = 1  # start with 1 second
        max_backoff = 60  # cap at 60 seconds
        while True:
            try:
                signal.pause()
            except KeyboardInterrupt:
                self.__log.warning('Program interrupted')
                peripheral_functions.get(3)()
                exit()
            except Exception:
                self.__log.exception("Bot wait loop failed")
                peripheral_functions.get(3)()

                # Apply exponential backoff
                self.__log.warning("Retrying in %s seconds", backoff)
                time.sleep(backoff)  # cooldown

                # Increase backoff for next time
                backoff = min(backoff * 2, max_backoff)
                continue  # DO NOT EXIT


def main():
    TelepotBot(TOKEN_TELEGRAM_BOT, admins).start()


if __name__ == '__main__':
    pass
