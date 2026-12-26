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

 - `TELEGRAM_SCORE_RANK_EMOJI_STYLE=circle`

> Supported values: `prism`, `circle`

Select a style for the score rank icon.

prism | circle
-|-
<img width="64" height="30" alt="SSSp" src="https://github.com/user-attachments/assets/f55eead3-14a5-440f-8354-ce78bca50899" /> | <img width="64" height="30" alt="SSSp" src="https://github.com/user-attachments/assets/388e14ba-eaca-459a-8feb-4065ce37a763" />

 - `BILIBILI=0`

> Supported values: `0`, `1`

Automatically search for related videos on Bilibili and post the results as replies below the thread.

 - `GEMINI=0`

> Supported values: `0`, `1`

Since Bilibili search results often contain a large amount of irrelevant content, you can use AI to filter the results a second time.

 - `DX_RATING_RISING=0`

> [!TIP]
> 1. To enable this feature, you need to place the resource files in the `assets` folder. Unfortunately, we cannot provide these resource files directly.
> 2. This will create a custom emoji pack using user account. Please make sure you have enough quota (Telegram limits it to 200). You can view the packs you've created so far at [@stickers](https://t.me/stickers).

> Supported values: `0`, `1`

When an rise in the DX Rating is detected, automatically generate an image and push it.

<img width="270" height="122" alt="image" src="https://github.com/user-attachments/assets/fdd60d38-593e-4ffc-841d-26de34a14db6" />

## LICENSE

Apache-2.0