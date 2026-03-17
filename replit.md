# Telegram Bot

## Overview

Telegram bot using Python that auto-translates messages and supports multiple languages.

## Stack

- **Language**: Python 3.11
- **Library**: python-telegram-bot v22
- **Translation**: deep-translator (Google Translate)

## Structure

```
telegram-bot/
└── bot.py       # Main bot file
pyproject.toml   # Python dependencies
uv.lock          # Lock file
```

## Features

- `/start` — Welcome message with user's name
- `/language {name}` — Set target translation language (e.g. `/language english`)
- `/all_language` — List all 20 supported languages in Khmer
- Auto-translate any message to the chosen language with quote reply and typing indicator

## Run

Workflow: `Telegram Bot` → `python telegram-bot/bot.py`

## Environment Variables

- `TELEGRAM_BOT_TOKEN` — Bot token from @BotFather (stored as secret)
