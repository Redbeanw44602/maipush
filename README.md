# MaiPush
MaiPush helps you push your recent Maimai DX gameplay logs to Telegram Channel, automatically fetches related videos from Bilibili, and uses LLM to further filter search results. This project is part of the [Maiserver](https://github.com/Redbeanw44602/maiserver) ecosystem.

<img width="472" height="529" alt="image" src="https://github.com/user-attachments/assets/ef0046c8-1173-4d5c-92cf-b98fc9d68d35" />

## Prerequisites
 - A working Maiserver API endpoint.
 - Telegram API ID + Hash; obtain it at https://my.telegram.org/apps.
 - Accounts with Telegram Premium.
 - Bot Token (created via [@BotFather](https://t.me/botfather)); the creator must have Premium.
 - *(optional)* Bilibili account
 - *(optional)* Gemini API

> In Telegram, the requirements for a bot to send custom emojis are quite strict. Simply put:
> 1. To send them in a group or private chat, the bot owner must have Telegram Premium, or the bot must have a [Collectible Username](https://core.telegram.org/api/fragment).
> 2. To send them in a channel, the bot must have a Collectible Username.
> 
> To obtain a Collectible Username for a bot, in addition to purchasing the username on Fragment, you must also pay a one-time upgrade fee (1,000 TON), which is too costly for most people. Therefore, this is not a viable option.
>
> MaiPush sends messages in the channel via Userbot, and then a regular bot replies to the messages sent by Userbot.

## Create a `.env` file

```
cp .env.example .env
```

Generally, lines that begin with `#` do not need to be modified, while lines that do not begin with `#` will likely need to be modified.

 - `TELEGRAM_SCORE_RANK_EMOJI_STYLE` - Select a style for the score rank icon

Supported values: `prism`, `circle` (default)

prism | circle
-|-
<img width="64" height="30" alt="SSSp" src="https://github.com/user-attachments/assets/f55eead3-14a5-440f-8354-ce78bca50899" /> | <img width="64" height="30" alt="SSSp" src="https://github.com/user-attachments/assets/388e14ba-eaca-459a-8feb-4065ce37a763" />

## LICENSE

Apache-2.0