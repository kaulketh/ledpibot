# LedPiBot operation manual

## Quick start

1. Start the bot with `bot.py` or the configured systemd service. The bot sends a message when it is ready.
2. Send **/start** in Telegram to open the effect menu.
3. Tap a category, then choose an effect. The bot confirms your selection.

Tap **Menu** to return to the categories while the effect keeps running. Tap **Stop** or send **/stop** to end it. Choosing a different effect replaces the current one.

Opening **/start**, **/help**, **/service** or **/Info** also stops the current effect or cancels its scheduled restart. Use **Menu** to browse during the [daily animation pause](#daily-animation-pause) and keep the scheduled restart. You can register commands with BotFather to show them in Telegram’s command menu.

## Effects

### Ring Effects

- **Aurora** — slow turquoise and violet waves move in opposite directions.
- **Vivid Aurora** — two drifting bands gradually change color.
- **Twin Comets** — turquoise and coral comets circle opposite each other with fading trails.
- **Triple Comets** — evenly spaced turquoise, amber and violet comets with fading trails.
- **Eclipse** — a soft-edged shadow travels around an amber ring.
- **Neon Collision** — cyan and pink lights meet twice per lap and send fading ripples around the ring.
- **Fireflies** — scattered LEDs glow and fade at different times in green and amber.
- **Color Gear** — six colored teeth rock back and forth while their hues shift.
- **Pinball** — a ball of light bounces between four illuminated bumpers.
- **Supernova** — light gathers at a point and bursts into waves. Each burst starts at a different point with a new color.
- **Kaleidoscope** — rotating mirror patterns change between threefold, fourfold and sixfold symmetry.

### Animations

- **Colors** — switches between solid colors at random intervals.
- **Colors 2** — fades between solid colors.
- **Rainbow** — a rainbow rotates around the ring.
- **Rainbow 2** — rainbow colors fade across the LEDs.
- **Theater** — colorful wipes and chases.
- **Theater 2** — a rainbow chase.

### Special Effects

- **Advent** — shows a candle calendar from November 27 through the end of December. In December, the LEDs represent days of the month, with red lights for Advent Sundays. Earlier in the year, an orange light circles the ring.
- **Candles** — every LED flickers like a candle.
- **Strobe** — rapid white flashes.

### Clocks

- **Clock 1** — red hours, blue minutes and a yellow seconds hand.
- **Clock 2** — red hours and blue minutes, with a blue sweep as the minute display advances.
- **Clock 3** — red hours, blue minutes and a growing green seconds arc, with dim yellow hour markers.
- **Clock 4** — overlapping color gradients for hours, minutes and seconds.
- **Clock 5** — red hours and blue minutes with a yellow pendulum.
- **Clock 6** — green minute and blue hour gradients.
- **Clock 7** — white minutes on the right in five-minute steps and blue hours on the left.

### Solid Colors

Set the entire ring to **Red**, **Blue**, **Green**, **White**, **Yellow**, **Orange** or **Violet**.

## Service commands

- **/service** — show the service menu.
- **/Info** — show GitHub release and commit information, hostname, IP address, memory and disk usage, and CPU load.
- **/Update** — install the latest code from the GitHub `master` branch and reboot the device.
- **/Restart** — restart `ledpibot.service` when the bot runs under systemd.
- **/Reboot** — reboot the device.
- **/help** — show the short guide in Telegram.

## Configuration

The bot reads the authorized chat ID and bot token from the local file `config/secrets.yaml`.

### Chat language

Set `language` to `German`, `English` or `French` for chat messages and button labels. The help text and service commands are in English. [Bot settings](config/settings.yaml)

```yaml
language:
  value: English
```

### Auto reboot

Enable `auto_reboot` to reboot the device at the configured local time. The bot reports the scheduled time at startup.

```yaml
auto_reboot:
  value: true
auto_reboot_time:
  value: '07:00'
```

### Auto brightness

Set daytime and nighttime brightness and the hours that define the daytime window. Brightness values range from 0 to 255.

```yaml
led_brightness_day:
  value: 200
led_brightness_night:
  value: 100
led_cut_off_morning:
  value: 7
led_cut_off_night:
  value: 17
```

### Auto start

Enable `auto_start` to restore the most recently active effect after a restart. If the latest history entry records a stop, the bot opens the effect menu.

```yaml
auto_start:
  value: true
```

### Daily animation pause

The daily animation pause is off by default. To enable it, update
[`config/settings.yaml`](config/settings.yaml) and restart the bot. Set
`stop_at` and `start_at` to different times in `HH:MM` format using the
Raspberry Pi’s local clock. The pause can span midnight.

```yaml
animation_schedule:
  value:
    enabled: true
    stop_at: '23:00'
    start_at: '07:00'
```

In this example, the LEDs turn off at 23:00. New effect selections are blocked
until 07:00, when the effect that was running at 23:00 starts again from the
beginning. Use **Stop** or **/stop** during the pause to cancel that restart.

If the bot restarts during the pause, an enabled `auto_start` waits until
`start_at` before restoring the last effect from history. A manual stop
recorded in the history cancels that restoration.

## Logging

The bot creates a `logs/` directory in the project root. With the shipped settings, the console shows messages at `INFO` level and above.

- `logs/info.log` — `INFO` and higher.
- `logs/error.log` — `ERROR` and higher.
- `logs/debug.log` — `DEBUG` and higher when `DEBUG_LOG` is enabled.
- `logs/history.log` — effect starts and stops. Auto start also checks rotated history files.

The console level and file rotation are configurable. [Logging settings](logger/logger.yaml)
