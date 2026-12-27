# Telegram alerts

Local searches work without Telegram. When enabled, the tracker sends a daily Excel snapshot with a summary and may send health warnings. The daily workbook can include contact details and your application notes. Use a private chat or a group where everyone should see those records. All profiles in this installation share one destination.

## 1. Make a bot

Open [@BotFather](https://t.me/BotFather) in Telegram, send **/newbot**, and follow the prompts to choose a name and username. Keep the returned token private. See the [official bot tutorial](https://core.telegram.org/bots/tutorial).

Copy telegram_config.example.json to **telegram_config.json** in the project root. Skip copying if you have already configured a bot. Paste the token into bot_token using a text editor. Leave enabled set to false while checking the destination.

## 2. Find the chat ID

Open the new bot in Telegram and press **Start**. For a group, add the bot, give it permission to send messages and files, then send **/start@YourBotUsername** in that group.

From your activated Python environment run the following command.

```sh
python -X utf8 telegram_send.py --chats
```

It reads recent incoming messages using [getUpdates](https://core.telegram.org/bots/api#getupdates). Copy the ID next to the intended chat into chat_id. Preserve the minus sign for a group. If the list is empty, send a fresh command and retry. A bot with a webhook or another process consuming updates may need a separate dedicated bot.

## 3. Verify and enable

```json
{
  "bot_token": "REPLACE_WITH_YOUR_TOKEN",
  "chat_id": "123456789",
  "enabled": false
}
```

```sh
python -X utf8 telegram_send.py --check
```

The check verifies the bot and chat without posting. Confirm the displayed destination. It does not test file upload permissions. Change enabled to **true** and save. The next successful update will attempt delivery. Check the console or update_log.txt for the delivery result.

Set enabled to **false** to stop delivery. If the token leaks, revoke it in BotFather and replace it locally. Never put the token in a Git commit, public issue, screenshot or browser URL.
