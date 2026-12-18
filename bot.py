import asyncio
import os
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

API_ID = int(os.environ.get("API_ID", "0"))
API_HASH = os.environ.get("API_HASH", "")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
DB_CHANNEL = int(os.environ.get("DB_CHANNEL", "0"))
OWNER_ID = int(os.environ.get("OWNER_ID", "0"))

WEB_URL = os.environ.get(
    "WEB_URL",
    "https://nuviflick-earn.e28989172.workers.dev/home",
)
BACKUP_URL = os.environ.get("BACKUP_URL", "https://t.me/MultiIndex")
AUTO_DELETE_SECONDS = int(os.environ.get("AUTO_DELETE_SECONDS", "120"))

app = Client(
    "survey_corps_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
    workers=16,
)


def is_owner(_, __, message):
    return OWNER_ID != 0 and message.from_user and message.from_user.id == OWNER_ID


owner_filter = filters.create(is_owner)


def info_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Web / Earning", url=WEB_URL)],
            [InlineKeyboardButton("Backup Channel", url=BACKUP_URL)],
        ]
    )


async def auto_delete_messages(chat_id: int, message_ids: list[int], delay: int):
    await asyncio.sleep(delay)
    try:
        await app.delete_messages(chat_id=chat_id, message_ids=message_ids)
        await app.send_message(
            chat_id=chat_id,
            text=(
                "File 2 minute poore hone par delete kar di gayi hai.\n"
                "Dobara chahiye toh purane link se dobara open karein."
            ),
            reply_markup=info_keyboard(),
        )
    except Exception:
        pass


@app.on_message(filters.private & filters.command("start"))
async def start_handler(client, message):
    if len(message.command) == 1:
        if OWNER_ID != 0 and message.from_user and message.from_user.id == OWNER_ID:
            await message.reply_text(
                "Survey Corps Admin Mode active hai.\n"
                "Koi bhi file, video, ya document bhejo—shareable link mil jayega.",
                reply_markup=info_keyboard(),
            )
        else:
            await message.reply_text(
                "Yeh bot sirf download links ke liye hai.",
                reply_markup=info_keyboard(),
            )
        return

    payload = message.command[1]
    if not payload.startswith("file_"):
        await message.reply_text("Invalid link.", reply_markup=info_keyboard())
        return

    try:
        msg_id = int(payload.replace("file_", "", 1))
    except ValueError:
        await message.reply_text("Invalid file ID.", reply_markup=info_keyboard())
        return

    warning_msg = await message.reply_text(
        "Dhyan dein: Yeh file 2 minute (120 seconds) mein automatic delete ho jayegi.\n"
        "Jaldi download/save kar lein.",
    )

    try:
        copied_file = await client.copy_message(
            chat_id=message.chat.id,
            from_chat_id=DB_CHANNEL,
            message_id=msg_id,
            protect_content=True,
            reply_markup=info_keyboard(),
        )
    except Exception:
        await message.reply_text(
            "File nahi mili ya available nahi hai.",
            reply_markup=info_keyboard(),
        )
        return

    asyncio.create_task(
        auto_delete_messages(
            chat_id=message.chat.id,
            message_ids=[copied_file.id, warning_msg.id],
            delay=AUTO_DELETE_SECONDS,
        )
    )


@app.on_message(
    filters.private
    & owner_filter
    & (filters.document | filters.video | filters.audio)
)
async def store_handler(client, message):
    copied = await message.copy(chat_id=DB_CHANNEL)
    bot_username = (await client.get_me()).username
    link = f"https://t.me/{bot_username}?start=file_{copied.id}"
    await message.reply_text(
        f"Saved in DB channel.\nShareable Link:\n{link}",
        reply_markup=info_keyboard(),
    )


@app.on_message(
    filters.private
    & ~owner_filter
    & (filters.document | filters.video | filters.audio)
)
async def block_upload(client, message):
    await message.reply_text(
        "Sirf admin hi files upload kar sakta hai.",
        reply_markup=info_keyboard(),
    )


app.run()
