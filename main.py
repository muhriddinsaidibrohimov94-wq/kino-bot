
import os
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler,
    MessageHandler, ContextTypes, filters
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 5264781611
BOT_USERNAME = "Kin0larm_uz_bot"
DB_FILE = "kinolar.json"


def load_movies():
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_movies():
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(movies, f, ensure_ascii=False)


movies = load_movies()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    count = len(movies)

    keyboard = [[
        InlineKeyboardButton(
            "🔗 Bot manzili",
            url=f"https://t.me/{BOT_USERNAME}"
        )
    ]]

    await update.message.reply_text(
        f"🎬 KINOLAR UZ BOT\n\n"
        f"🍿 Yuklangan kinolar: {count} ta\n\n"
        f"🔎 Kino ko‘rish uchun uning kodini yuboring!\n\n"
        f"🔗 https://t.me/{BOT_USERNAME}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def video_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    context.user_data["new_video"] = update.message.video.file_id
    context.user_data.pop("new_title", None)

    await update.message.reply_text("🎬 Kino nomini yuboring:")


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.strip()

    if user_id == ADMIN_ID and "new_video" in context.user_data:
        if "new_title" not in context.user_data:
            context.user_data["new_title"] = text
            await update.message.reply_text("🔢 Endi kino kodini yuboring:")
            return

        code = text
        movies[code] = {
            "file_id": context.user_data.pop("new_video"),
            "title": context.user_data.pop("new_title")
        }
        save_movies()

        await update.message.reply_text(
            f"✅ {movies[code]['title']} saqlandi!\n"
            f"📌 Kod: {code}\n"
            f"🎬 Jami kinolar: {len(movies)} ta"
        )
        return

    if text in movies:
        movie = movies[text]

        if isinstance(movie, str):
            await update.message.reply_video(video=movie)
        else:
            await update.message.reply_video(
                video=movie["file_id"],
                caption=f"🎬 {movie['title']}"
            )
    else:
        await update.message.reply_text(
            "❌ Bunday kino kodi topilmadi."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎬 Kino ko‘rish uchun kino kodini yuboring."
    )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN sozlamasi kiritilmagan")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.VIDEO, video_handler))
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, text_handler
    ))

    print("Bot ishga tushdi!")
    app.run_polling()


if __name__ == "__main__":
    main()
