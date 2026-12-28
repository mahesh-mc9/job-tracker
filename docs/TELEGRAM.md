![Telegram](assets/telegram.png)

<div align="center">

[MC Scout](../README.md) &nbsp; · &nbsp; [Classic](CLASSIC.md) &nbsp; · &nbsp; [Setup](SETUP.md) &nbsp; · &nbsp; [Search & Excel](MANUAL.md) &nbsp; · &nbsp; **Telegram** &nbsp; · &nbsp; [Contribute](CONTRIBUTING.md)

</div>

> **Classic edition** · These instructions use Python. For the Windows dashboard, follow the [MC Scout guide](SCOUT.md).

# Send a workbook to your phone

Telegram is optional. You can use the tracker locally for as long as you like. When enabled, the bot sends a daily Excel snapshot with a summary and can alert you to search problems.

| 01 · Create | 02 · Connect | 03 · Enable |
| --- | --- | --- |
| Get a token from BotFather | Find the destination chat | Verify it before sharing files |

> [!IMPORTANT]
> Your daily workbook can include application notes and contact details. **Every profile in this installation shares one destination.** Start with your private chat.

## 1. Create your bot

1. Open [@BotFather](https://t.me/BotFather) in Telegram. Send `/newbot` and follow the prompts for a name and username.
2. Copy [telegram_config.example.json](../telegram_config.example.json) to **telegram_config.json** beside **run_update.py**. Keep an existing configuration if you already have one.
3. Paste your token into **bot_token** using a text editor. Leave **chat_id** empty and **enabled** set to `false`. Save the file.

## 2. Choose a destination

| Destination | What to do in Telegram |
| --- | --- |
| **Private chat** | Open your new bot and tap **Start**. |
| **Group** | Add the bot, allow messages and file uploads, then send `/start@YourBotUsername` in the group. |

In your [activated terminal](SETUP.md#open-your-terminal), run this command from the project folder.

```sh
python -X utf8 -m job_tracker.telegram_send --chats
```

Find the intended chat in the output and copy its number into **chat_id**. Keep the minus sign if there is one. The values below are examples.

```json
{
  "bot_token": "REPLACE_WITH_YOUR_TOKEN",
  "chat_id": "123456789",
  "enabled": false
}
```

## 3. Verify before sending

```sh
python -X utf8 -m job_tracker.telegram_send --check
```

- [ ] The check starts with **OK**.
- [ ] The bot username and destination match what you intended.
- [ ] You’re comfortable sharing the daily workbook with everyone in that chat.

Change **enabled** to `true` and save. The next successful update will attempt delivery. The check itself sends nothing and cannot confirm upload permissions.

<details>
<summary><strong>Nothing arrived? Check these three things</strong></summary>

| Symptom | Next step |
| --- | --- |
| Empty chat list | Send a fresh command to the bot and retry. A webhook or another app may already consume updates. |
| Bot or chat check fails | Verify the token, chat ID and group membership. |
| Check passes but delivery fails | Confirm file permissions, the enabled setting and the latest run output. For Windows tasks, read **update_log.txt**. |

</details>

> [!CAUTION]
> Set **enabled** to `false` to pause delivery. If a token leaks, revoke it through BotFather and replace it locally. Keep credentials out of screenshots, browser URLs, Git and public issues.

[Official bot tutorial](https://core.telegram.org/bots/tutorial) · [How Telegram updates work](https://core.telegram.org/bots/api#getupdates)

---

[← Project home](../README.md) &nbsp; · &nbsp; [Next · Contribute](CONTRIBUTING.md)
