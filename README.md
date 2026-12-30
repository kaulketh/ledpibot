# LedPiBot

[![Latest release](https://img.shields.io/github/v/release/kaulketh/ledpibot?color=red)](https://github.com/kaulketh/ledpibot/releases)
![Release date](https://img.shields.io/github/release-date/kaulketh/ledpibot?color=red)
![Last commit](https://img.shields.io/github/last-commit/kaulketh/ledpibot?color=red)
![Repository size](https://img.shields.io/github/repo-size/kaulketh/ledpibot?color=blue)
![Platform](https://img.shields.io/badge/platform-Raspberry%20Pi%20OS-yellow)
![Languages](https://img.shields.io/github/languages/count/kaulketh/ledpibot?color=yellowgreen)
![Top language](https://img.shields.io/github/languages/top/kaulketh/ledpibot?color=darkgreen)
[![License](https://img.shields.io/github/license/kaulketh/ledpibot?color=darkred)](UNLICENSE)

**A wooden wreath with 24 LED candles, controlled from Telegram.**

Use the Telegram menu to switch between flickering candles, rainbow animations,
comets, clock faces, an Advent calendar and solid colors.

[Operation manual](MANUAL.md) · [Hardware and parts](hardware/HARDWARE.md) · [Build photos and demos](hardware/IMPRESSIONS.md)

![Wooden wreath fitted with LED candles](hardware/media/wreath2.jpg)

## Install on Raspberry Pi OS

The original build uses a Raspberry Pi Zero W with 24 WS2812B LEDs connected to
GPIO 18 (PWM). Run the following commands on your Raspberry Pi.

### 1. Set up Python

Install the system tools and put the Python packages in a virtual environment.
This follows the [Raspberry Pi OS guidance for Python packages](https://www.raspberrypi.com/documentation/computers/os.html#use-python-on-a-raspberry-pi).

```bash
sudo apt update
sudo apt install git python3 python3-venv

git clone https://github.com/kaulketh/ledpibot.git
cd ledpibot
python3 -m venv .venv
.venv/bin/python -m pip install telepot urllib3 PyYAML rpi-ws281x
```

| Python package | Used for |
| --- | --- |
| [telepot](https://pypi.org/project/telepot/) | Telegram commands and reply keyboards |
| [urllib3](https://pypi.org/project/urllib3/) | HTTP transport and connection error handling |
| [PyYAML](https://pypi.org/project/PyYAML/) | Bot and logging configuration |
| [rpi-ws281x](https://pypi.org/project/rpi-ws281x/) | Driving the WS2812B LEDs |

If pip needs to build `rpi-ws281x` from source, install `build-essential`
and `python3-dev` with apt, then retry the pip command. LedPiBot rotates its
own log files. See the [logging settings](logger/logger.yaml).

### 2. Configure Telegram and the LEDs

Create a bot with [BotFather](https://core.telegram.org/bots/features#creating-a-new-bot)
and send it a message from the private chat you want to authorize. Get the chat
ID from `message.chat.id` in the response to Telegram's
[`getUpdates`](https://core.telegram.org/bots/api#getupdates) method.

Create `config/secrets.yaml` with the following structure. Replace the example
chat ID with yours as an unquoted integer and keep the token private.

```yaml
telegram:
  chat_ids:
    thk: 123456789
  bot:
    token: "YOUR_BOT_TOKEN"
```

Review the LED count, GPIO pin and brightness in [`config/settings.yaml`](config/settings.yaml).
The shipped settings also enable a daily reboot at 07:00 local time. Set
`auto_reboot.value` to `false` if you want to disable it.

### 3. Start the bot

The default GPIO 18 PWM setup requires elevated privileges for the LED driver.
Start the bot from the checkout using the virtual environment's interpreter.
See the [driver's PWM documentation](https://github.com/jgarff/rpi_ws281x#pwm).

```bash
sudo .venv/bin/python bot.py
```

Send **/start** in Telegram to open the effect menu. Choose a category and an
effect, or send **/stop** to turn the LEDs off. See the [operation manual](MANUAL.md)
for all effects and commands.

## Start automatically with systemd

After testing the bot in the foreground, stop it with **Ctrl+C**. Save the
following as `/etc/systemd/system/ledpibot.service` and replace
`/home/your-user/ledpibot` in both places with your checkout's absolute path.

```ini
[Unit]
Description=LedPiBot
Wants=network-online.target
After=network-online.target

[Service]
WorkingDirectory=/home/your-user/ledpibot
ExecStart=/home/your-user/ledpibot/.venv/bin/python bot.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now ledpibot.service
sudo journalctl -u ledpibot.service -f
```

To update this checkout, run `git pull --ff-only` from the project directory
and restart the service with `sudo systemctl restart ledpibot.service`.
The Telegram `/Update` command expects the original deployment path
`/home/pi/bot`.

## License

[LICENSE](LICENSE) · [UNLICENSE](UNLICENSE)
