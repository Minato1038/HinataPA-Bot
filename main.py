
import os
import sqlite3
import random
import time
from datetime import date

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN")
DB = "hinatapa.db"

conn = sqlite3.connect(DB, check_same_thread=False)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("""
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

cur.execute("""
CREATE TABLE IF NOT EXISTS daily (
    user_id INTEGER PRIMARY KEY,
    last_claim TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS challenges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    challenger INTEGER,
    opponent INTEGER,
    stake INTEGER,
    status TEXT DEFAULT 'pending',
    created REAL
)
""")

conn.commit()


def player(user):
    return cur.execute(
        "SELECT * FROM players WHERE user_id=?",
        (user.id,)
    ).fetchone()


def rank_name(xp):
    if xp >= 10000:
        return "Sage of Six Paths"
    if xp >= 5000:
        return "Kage"
    if xp >= 2500:
        return "Jonin"
    if xp >= 1000:
        return "Chunin"
    return "Genin"


def add_ryo(user_id, amount):
    cur.execute(
        "UPDATE players SET ryo=ryo+? WHERE user_id=?",
        (amount, user_id)
    )
    conn.commit()


def register_user(user):
    if player(user):
        return False

    cur.execute("""
        INSERT INTO players
        (user_id, username, shinobi_name, joined)
        VALUES (?, ?, ?, ?)
    """, (
        user.id,
        user.username or user.first_name,
        user.first_name,
        str(date.today())
    ))
    conn.commit()
    return True


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🍃 WELCOME TO HINATAPA SHINOBI WORLD!\n\n"
        "Begin your ninja journey today!\n\n"
        "/register - Register\n"
        "/help - All commands"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🍃 HINATAPA COMMANDS\n\n"
        "ACCOUNT\n"
        "/register\n/profile\n/balance\n/rank\n\n"
        "ECONOMY\n"
        "/daily\n/work\n/leaderboard\n\n"
        "GAMES\n"
        "/games\n/missing\n/unscramble\n/whoswho\n\n"
        "CHALLENGE\n"
        "Reply to a player's message:\n"
        "/challenge 100\n"
        "/challenge 200"
    )


async def register(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if register_user(update.effective_user):
        await update.message.reply_text(
            "🎉 Registration successful!\n"
            "Starting balance: 1000 Ryō"
        )
    else:
        await update.message.reply_text("You are already registered!")


async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    p = player(update.effective_user)

    if not p:
        await update.message.reply_text("Register first using /register")
        return

    await update.message.reply_text(
        f"🍃 SHINOBI PROFILE\n\n"
        f"Name: {p['shinobi_name']}\n"
        f"Ryō: {p['ryo']}\n"
        f"XP: {p['xp']}\n"
        f"Rank: {rank_name(p['xp'])}"
    )


async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    p = player(update.effective_user)

    if not p:
        await update.message.reply_text("Register first!")
        return

    await update.message.reply_text(f"💰 Your balance: {p['ryo']} Ryō")


async def rank(update: Update, context: ContextTypes.DEFAULT_TYPE):
    p = player(update.effective_user)

    if not p:
        await update.message.reply_text("Register first!")
        return

    await update.message.reply_text(
        f"🏆 Your rank: {rank_name(p['xp'])}"
    )


async def daily(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    p = player(user)

    if not p:
        await update.message.reply_text("Register first!")
        return

    today = str(date.today())
    old = cur.execute(
        "SELECT last_claim FROM daily WHERE user_id=?",
        (user.id,)
    ).fetchone()

    if old and old["last_claim"] == today:
        await update.message.reply_text("You already collected today's reward!")
        return

    reward = 300
    add_ryo(user.id, reward)

    cur.execute("""
        INSERT OR REPLACE INTO daily (user_id, last_claim)
        VALUES (?, ?)
    """, (user.id, today))
    conn.commit()

    await update.message.reply_text(
        f"🎁 Daily reward collected!\n+{reward} Ryō"
    )


async def work(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not player(user):
        await update.message.reply_text("Register first!")
        return

    now = time.time()
    last = context.user_data.get("last_work", 0)

    if now - last < 60:
        await update.message.reply_text("⏳ Wait before working again!")
        return

    reward = random.randint(50, 150)
    context.user_data["last_work"] = now
    add_ryo(user.id, reward)

    await update.message.reply_text(
        f"🍃 Mission completed!\nYou earned {reward} Ryō."
    )


async def leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rows = cur.execute(
        "SELECT shinobi_name, ryo FROM players ORDER BY ryo DESC LIMIT 10"
    ).fetchall()

    if not rows:
        await update.message.reply_text("No Shinobi registered yet.")
        return

    result = "🏆 SHINOBI LEADERBOARD\n\n"

    for i, p in enumerate(rows, 1):
        result += f"{i}. {p['shinobi_name']} — {p['ryo']} Ryō\n"

    await update.message.reply_text(result)


async def games(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎮 SHINOBI GAMES\n\n"
        "/missing - Missing Letters\n"
        "/unscramble - Unscramble\n"
        "/whoswho - Guess the character"
    )


WORDS = [
    ("S _ S _ K E", "SASUKE"),
    ("N _ R _ T O", "NARUTO"),
    ("I _ A C H I", "ITACHI"),
    ("K _ K A S H I", "KAKASHI"),
    ("M _ N A T O", "MINATO"),
]

SCRAMBLES = [
    ("TICHAI", "ITACHI"),
    ("RANUTO", "NARUTO"),
    ("KAKHASI", "KAKASHI"),
    ("SASKEU", "SASUKE"),
    ("NOMITA", "MINATO"),
]

CLUES = [
    ("I am the Copy Ninja.", "KAKASHI"),
    ("I am the Yellow Flash.", "MINATO"),
    ("I am the Uchiha prodigy.", "ITACHI"),
    ("I dream of becoming Hokage.", "NARUTO"),
]


async def missing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q, a = random.choice(WORDS)
    context.user_data["game_answer"] = a
    await update.message.reply_text(
        f"🔤 MISSING LETTERS\n\n{q}\n\nGuess the character!"
    )


async def unscramble(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q, a = random.choice(SCRAMBLES)
    context.user_data["game_answer"] = a
    await update.message.reply_text(
        f"🔀 UNSCRAMBLE\n\n{q}\n\nFind the correct word!"
    )


async def whoswho(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q, a = random.choice(CLUES)
    context.user_data["game_answer"] = a
    await update.message.reply_text(
        f"❓ WHO'S WHO?\n\n{q[0]}\n\nWho am I?"
    )


async def game_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    answer = context.user_data.get("game_answer")

    if not answer or not update.message or not update.message.text:
        return

    if update.message.text.strip().upper() != answer:
        return

    context.user_data.pop("game_answer", None)
    p = player(update.effective_user)

    if p:
        add_ryo(update.effective_user.id, 100)
        cur.execute(
            "UPDATE players SET xp=xp+10 WHERE user_id=?",
            (update.effective_user.id,)
        )
        conn.commit()

    await update.message.reply_text(
        "🎉 CORRECT ANSWER!\n\n+100 Ryō\n+10 XP"
    )


async def challenge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    challenger = update.effective_user
    message = update.message

    if not message.reply_to_message:
        await message.reply_text(
            "Reply to the opponent's message with:\n"
            "/challenge 100\nor\n/challenge 200"
        )
        return

    opponent = message.reply_to_message.from_user

    if opponent.is_bot or opponent.id == challenger.id:
        await message.reply_text("Invalid opponent!")
        return

    if len(context.args) != 1 or not context.args[0].isdigit():
        await message.reply_text("Use /challenge 100 or /challenge 200")
        return

    stake = int(context.args[0])

    if stake not in (100, 200):
        await message.reply_text("Allowed stakes: 100 or 200 Ryō.")
        return

    p1 = player(challenger)
    p2 = player(opponent)

    if not p1 or not p2:
        await message.reply_text("Both players must register first.")
        return

    if p1["ryo"] < stake or p2["ryo"] < stake:
        await message.reply_text("Both players need enough Ryō.")
        return

    cur.execute("""
        INSERT INTO challenges
        (challenger, opponent, stake, created)
        VALUES (?, ?, ?, ?)
    """, (challenger.id, opponent.id, stake, time.time()))

    cid = cur.lastrowid
    conn.commit()

    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ ACCEPT", callback_data=f"accept_{cid}"),
        InlineKeyboardButton("❌ DECLINE", callback_data=f"decline_{cid}")
    ]])

    await message.reply_text(
        f"⚔️ SHINOBI CHALLENGE!\n\n"
        f"{challenger.first_name} challenged {opponent.first_name}!\n\n"
        f"💰 Stake: {stake} Ryō each\n"
        f"🏆 Total prize: {stake * 2} Ryō\n\n"
        "Waiting for opponent's response...",
        reply_markup=keyboard
    )


async def challenge_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    action, cid = query.data.split("_")
    cid = int(cid)

    cur.execute("BEGIN IMMEDIATE")

    c = cur.execute(
        "SELECT * FROM challenges WHERE id=?",
        (cid,)
    ).fetchone()

    if not c or c["status"] != "pending":
        conn.rollback()
        await query.edit_message_text("This challenge is no longer available.")
        return

    if query.from_user.id != c["opponent"]:
        conn.rollback()
        await query.answer("This challenge is not for you!", show_alert=True)
        return

    if action == "decline":
        cur.execute(
            "UPDATE challenges SET status='declined' WHERE id=?",
            (cid,)
        )
        conn.commit()
        await query.edit_message_text("❌ Challenge declined.")
        return

    p1 = cur.execute(
        "SELECT ryo FROM players WHERE user_id=?",
        (c["challenger"],)
    ).fetchone()

    p2 = cur.execute(
        "SELECT ryo FROM players WHERE user_id=?",
        (c["opponent"],)
    ).fetchone()

    if not p1 or not p2 or p1["ryo"] < c["stake"] or p2["ryo"] < c["stake"]:
        cur.execute(
            "UPDATE challenges SET status='cancelled' WHERE id=?",
            (cid,)
        )
        conn.commit()
        await query.edit_message_text("Challenge cancelled: insufficient balance.")
        return

    cur.execute(
        "UPDATE players SET ryo=ryo-? WHERE user_id=?",
        (c["stake"], c["challenger"])
    )
    cur.execute(
        "UPDATE players SET ryo=ryo-? WHERE user_id=?",
        (c["stake"], c["opponent"])
    )
    cur.execute(
        "UPDATE challenges SET status='accepted' WHERE id=?",
        (cid,)
    )
    conn.commit()

    await query.edit_message_text(
        "⚔️ CHALLENGE ACCEPTED!\n\n"
        "Both players have entered the match.\n"
        "The match result and winner payout feature is not implemented yet."
    )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN secret is missing!")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("register", register))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("balance", balance))
    app.add_handler(CommandHandler("rank", rank))
    app.add_handler(CommandHandler("daily", daily))
    app.add_handler(CommandHandler("work", work))
    app.add_handler(CommandHandler("leaderboard", leaderboard))
    app.add_handler(CommandHandler("games", games))
    app.add_handler(CommandHandler("missing", missing))
    app.add_handler(CommandHandler("unscramble", unscramble))
    app.add_handler(CommandHandler("whoswho", whoswho))
    app.add_handler(CommandHandler("challenge", challenge))

    app.add_handler(
        CallbackQueryHandler(
            challenge_button,
            pattern=r"^(accept|decline)_\d+$"
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            game_answer
        )
    )

    print("HinataPA is running!")
    app.run_polling()


if __name__ == "__main__":
    main()
