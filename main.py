
import os
import json
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CommandHandler,
    MessageHandler, ContextTypes, filters
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 5264781611
BOT_USERNAME = "@Kin0larm_uz_bot"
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
    await update.message.reply_text(
        f"🎬 KINOLAR UZ\n\n"
        f"🍿 Yuklangan kinolar: {len(movies)} ta\n\n"
        f"🔎 Kino kodini yuboring!\n"
        f"🔗 Bizning manzil: {BOT_USERNAME}"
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
            await update.message.reply_text("🔢 Kino kodini yuboring:")
            return

        code = text
        movies[code] = {
            "file_id": context.user_data.pop("new_video"),
            "title": context.user_data.pop("new_title"),
            "views": 0
        }
        save_movies()

        await update.message.reply_text(
            f"✅ Kino saqlandi!\n"
            f"🎬 {movies[code]['title']}\n"
            f"🔢 Kod: {code}"
        )
        return

    if text in movies:
        movie = movies[text]

        if isinstance(movie, str):
            movie = {
                "file_id": movie,
                "title": "Kino",
                "views": 0
            }
            movies[text] = movie

        movie["views"] = movie.get("views", 0) + 1
        save_movies()

        caption = (
            f"🎬 {movie['title']}\n\n"
            f"🔢 Kod: {text}\n"
            f"👁 Ko‘rishlar: {movie['views']}\n\n"
            f"🔗 Bizning manzil: {BOT_USERNAME}"
        )

        await update.message.reply_video(
            video=movie["file_id"],
            caption=caption
        )
    else:
        await update.message.reply_text(
            "❌ Bunday kino kodi topilmadi."
        )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN sozlamasi kiritilmagan")

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.VIDEO, video_handler))
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, text_handler
    ))

    print("Bot ishga tushdi!")
    app.run_polling()


if __name__ == "__main__":
    main()
