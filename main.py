import re
import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters

BOT_TOKEN = "8326558704:AAFcjykMXjxCZDOkvq5hTna9JvwUFEic778"
CHANNEL_ID = -1003784630199  # your channel id


FOOTER = "\n\nWatch here @TERA_CLOUDBOT"


ALLOWED_DOMAINS = [
    "1024.com",
    "terabox.com",
    "1024terabox.com",
    "teraboxshare.com",
]

# 🔎 Extract links
def extract_links(text):
    return re.findall(r'(https?://[^\s]+)', text)

# 🔁 Replace terasharefile → 1024terabox
def replace_links(text):
    return re.sub(
        r'https?://terasharefile\.com',
        'https://1024terabox.com',
        text,
        flags=re.IGNORECASE
    )

# ✅ Check allowed links
def has_allowed_link(text):
    links = extract_links(text)
    return any(domain in link.lower() for link in links for domain in ALLOWED_DOMAINS)

# ✏️ Add footer
def add_footer(text):
    if FOOTER.strip() in text:
        return text
    return text + FOOTER

# 🚀 Safe send (handles flood control)
async def safe_send(func, *args, **kwargs):
    while True:
        try:
            return await func(*args, **kwargs)
        except RetryAfter as e:
            wait_time = int(e.retry_after) + 1
            print(f"⏳ Flood control. Waiting {wait_time}s...")
            await asyncio.sleep(wait_time)

# 📩 Handle text
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""
    updated_text = replace_links(text)

    if has_allowed_link(updated_text):
        final_text = add_footer(updated_text)

        await safe_send(
            context.bot.send_message,
            chat_id=CHANNEL_ID,
            text=final_text,
            disable_web_page_preview=False
        )

        await asyncio.sleep(2)  # small delay to avoid flood

# 📷 Handle photo
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    caption = update.message.caption or ""
    updated_caption = replace_links(caption)

    if has_allowed_link(updated_caption):
        final_caption = add_footer(updated_caption)
        photo = update.message.photo[-1].file_id

        await safe_send(
            context.bot.send_photo,
            chat_id=CHANNEL_ID,
            photo=photo,
            caption=final_caption
        )

        await asyncio.sleep(2)  # delay prevents flood

# 🚀 Start bot
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))

    print("✅ Bot running with flood protection...")
    app.run_polling()

if __name__ == "__main__":
    main()
