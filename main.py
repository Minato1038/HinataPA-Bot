import os
import sqlite3
from datetime import date
from html import escape

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
DB_NAME = "hinatapa.db"


# =============== DATABASE ===============

def connect_db():
    return sqlite3.connect(DB_NAME)


def setup_database():
    with connect_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS players (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                shinobi_name TEXT,
                ryo INTEGER DEFAULT 1000,
                xp INTEGER DEFAULT 0,
                level INTEGER DEFAULT 1,
                joined TEXT
            )
        """)


def get_player(user_id):
    with connect_db() as db:
        return db.execute(
            "SELECT * FROM players WHERE user_id = ?",
            (user_id,)
        ).fetchone()


def get_rank(xp):
    if xp >= 10000:
        return "Sage of Six Paths"
    elif xp >= 5000:
        return "Kage"
    elif xp >= 2500:
        return "Jonin"
    elif xp >= 1000:
        return "Chunin"
    return "Genin"


# =============== START ===============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🍃 WELCOME TO HINATAPA 🍃\n\n"
        "Your Shinobi adventure begins here!\n\n"
        "⚔️ Create your Shinobi identity.\n"
        "💰 Earn and collect Ryō.\n"
        "🥷 Rise through the ranks.\n"
        "🏆 Build your legacy.\n\n"
        "Use /register to begin.\n"
        "Use /help to explore commands."
    )


# =============== HELP ===============

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🍃 HINATAPA COMMANDS 🍃\n\n"
        "/start - Welcome menu\n"
        "/register - Register as a Shinobi\n"
        "/profile - View your profile\n"
        "/balance - Check your Ryō\n"
        "/rank - Check your rank\n"
        "/help - Command list"
    )


# =============== REGISTER ===============

async def register(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if get_player(user.id):
        await update.message.reply_text(
            "⚠️ You are already registered!\n"
            "Use /profile to see your profile."
        )
        return

    shinobi_name = " ".join(context.args).strip()

    if not shinobi_name:
        await update.message.reply_text(
            "Choose your Shinobi name!\n\n"
            "Example: /register Naruto"
        )
        return

    if len(shinobi_name) > 24:
        await update.message.reply_text(
            "Your Shinobi name must be 24 characters or fewer."
        )
        return

    with connect_db() as db:
        db.execute("""
            INSERT INTO players
            (user_id, username, shinobi_name, ryo, xp, level, joined)
            VALUES (?, ?, ?, 1000, 0, 1, ?)
        """, (
            user.id,
            user.username or "",
            shinobi_name,
            date.today().isoformat()
        ))

    await update.message.reply_text(
        f"🍃 Welcome, {escape(shinobi_name)}!\n\n"
        "Your Shinobi registration is complete.\n"
        "🎁 Starting Ryō: 1,000\n"
        "⭐ Level: 1\n"
        "🥷 Rank: Genin\n\n"
        "Your journey begins now!"
    )


# =============== PROFILE ===============

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    player = get_player(update.effective_user.id)

    if not player:
        await update.message.reply_text(
            "You are not registered!\n"
            "Use /register YourName"
        )
        return

    user_id, username, name, ryo, xp, level, joined = player

    await update.message.reply_text(
        "🥷 SHINOBI PROFILE 🥷\n\n"
        f"Name: {escape(name)}\n"
        f"Username: @{escape(username) if username else 'None'}\n"
        f"Level: {level}\n"
        f"XP: {xp}\n"
        f"Rank: {get_rank(xp)}\n"
        f"Ryō: {ryo:,} 💰\n"
        f"Joined: {joined}"
    )


# =============== BALANCE ===============

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    player = get_player(update.effective_user.id)

    if not player:
        await update.message.reply_text(
            "Register first using /register YourName"
        )
        return

    await update.message.reply_text(
        f"💰 Your balance: {player[3]:,} Ryō"
    )


# =============== RANK ===============

async def rank(update: Update, context: ContextTypes.DEFAULT_TYPE):
    player = get_player(update.effective_user.id)

    if not player:
        await update.message.reply_text(
            "Register first using /register YourName"
        )
        return

    xp = player[4]

    await update.message.reply_text(
        "🏆 SHINOBI RANK 🏆\n\n"
        f"Name: {escape(player[2])}\n"
        f"Current rank: {get_rank(xp)}\n"
        f"XP: {xp:,}"
    )


# =============== MAIN ===============

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing!")

    setup_database()

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("register", register))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("balance", balance))
    app.add_handler(CommandHandler("rank", rank))

    print("HinataPA Core System is running!")

    app.run_polling()


if __name__ == "__main__":
    main()
