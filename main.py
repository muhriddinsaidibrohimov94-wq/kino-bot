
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
    except:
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
        await update.message.reply_text("Siz admin emassiz.")
        return

    context.user_data["new_video"] = update.message.video.file_id
    context.user_data.pop("new_title", None)
    await update.message.reply_text("🎬 Kino nomini yuboring:")


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    txt = update.message.text.strip()

    if user.id == ADMIN_ID and "new_video" in context.user_data:
        if "new_title" not in context.user_data:
            context.user_data["new_title"] = txt
            await update.message.reply_text("🔢 Kino kodini yuboring:")
            return

        code = txt
        movies[code] = {
            "file_id": context.user_data.pop("new_video"),
            "title": context.user_data.pop("new_title"),
            "views": 0,
            "viewers": {}
        }
        save_movies()
        await update.message.reply_text("✅ Kino saqlandi!")
        return

    if txt not in movies:
        await update.message.reply_text("❌ Bunday kino kodi topilmadi.")
        return

    movie = movies[txt]

    if isinstance(movie, str):
        movie = {
            "file_id": movie,
            "title": "Kino",
            "views": 0,
            "viewers": {}
        }
        movies[txt] = movie

    movie.setdefault("views", 0)
    movie.setdefault("viewers", {})

    movie["views"] += 1
    movie["viewers"][str(user.id)] = {
        "name": user.full_name,
        "username": user.username or "username yo‘q",
        "id": user.id
    }

    save_movies()

    await update.message.reply_video(
        video=movie["file_id"],
        caption=(
            f"🎬 {movie['title']}\n\n"
            f"🔢 Kod: {txt}\n"
            f"👁 So‘rovlar: {movie['views']}\n\n"
            f"🔗 Bizning manzil: {BOT_USERNAME}"
        )
    )


async def stat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Bu buyruq faqat admin uchun.")
        return

    if not context.args:
        total = sum(
            m.get("views", 0) if isinstance(m, dict) else 0
            for m in movies.values()
        )

        result = (
            "📊 KINO BOT STATISTIKASI\n\n"
            f"🎬 Jami kinolar: {len(movies)} ta\n"
            f"👁 Jami so‘rovlar: {total} ta\n\n"
            "🎞 Kinolar:"
        )

        for code, movie in movies.items():
            title = movie.get("title", "Kino") if isinstance(movie, dict) else "Kino"
            views = movie.get("views", 0) if isinstance(movie, dict) else 0
            result += f"\n\n🎬 {title}\n🔢 Kod: {code}\n👁 {views} ta"

        await update.message.reply_text(result[:4000])
        return

    code = context.args[0]

    if code not in movies:
        await update.message.reply_text("❌ Bunday kino kodi yo‘q.")
        return

    movie = movies[code]
    if isinstance(movie, str):
        movie = {"title": "Kino", "views": 0, "viewers": {}}

    viewers = movie.get("viewers", {})

    result = (
        f"🎬 {movie.get('title', 'Kino')}\n"
        f"🔢 Kod: {code}\n"
        f"👁 So‘rovlar: {movie.get('views', 0)}\n"
        f"👥 Odamlar: {len(viewers)} ta\n\n"
    )

    for p in viewers.values():
        result += (
            f"👤 {p['name']}\n"
            f"🔗 @{p['username']}\n"
            f"🆔 {p['id']}\n\n"
        )

    await update.message.reply_text(result[:4000])


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN sozlamasi kiritilmagan")

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stat", stat_command))
    app.add_handler(MessageHandler(filters.VIDEO, video_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))

    print("Bot ishga tushdi!")
    app.run_polling()


if __name__ == "__main__":
    main()
