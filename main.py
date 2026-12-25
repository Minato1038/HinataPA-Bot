import os
import random
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")

CHARACTERS = {
    "naruto": "Naruto Uzumaki — the Seventh Hokage, wielder of Kurama's power and master of the Rasengan.",
    "sasuke": "Sasuke Uchiha — a powerful Uchiha who possesses the Sharingan and Rinnegan.",
    "itachi": "Itachi Uchiha — a legendary shinobi known for his intelligence and Mangekyo Sharingan.",
    "minato": "Minato Namikaze — the Fourth Hokage, known as the Yellow Flash.",
    "kakashi": "Kakashi Hatake — the Copy Ninja and Sixth Hokage.",
    "madara": "Madara Uchiha — one of the legendary founders of Konohagakure.",
    "obito": "Obito Uchiha — a shinobi whose actions changed the course of the Fourth Shinobi World War.",
    "hinata": "Hinata Hyuga — a member of the Hyuga clan who possesses the Byakugan.",
    "jiraiya": "Jiraiya — one of the Legendary Sannin and Naruto's master.",
    "pain": "Pain — the leader of Akatsuki who wielded the Rinnegan.",
}

JUTSU = {
    "rasengan": "Rasengan — a powerful spinning sphere of chakra created by Minato.",
    "chidori": "Chidori — Kakashi's lightning-based technique, later mastered by Sasuke.",
    "amaterasu": "Amaterasu — black flames produced by Mangekyo Sharingan.",
    "kamui": "Kamui — Obito's space-time ninjutsu.",
    "susanoo": "Susanoo — a powerful chakra avatar manifested by certain Mangekyo Sharingan users.",
    "shadow clone": "Shadow Clone Jutsu — creates physical copies of the user.",
    "flying raijin": "Flying Raijin — Minato's space-time ninjutsu.",
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🍃 Welcome to HinataPA Bot!\n\n"
        "Your Naruto Shinobi assistant.\n\n"
        "Commands:\n"
        "/help - Show commands\n"
        "/character Naruto - Character information\n"
        "/jutsu Rasengan - Jutsu information\n"
        "/quiz - Start a Naruto quiz"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/character <name> - Character details\n"
        "/jutsu <name> - Jutsu details\n"
        "/quiz - Random Naruto question"
    )

async def character(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = " ".join(context.args).lower()

    if not name:
        await update.message.reply_text("Usage: /character Naruto")
        return

    result = CHARACTERS.get(name)

    await update.message.reply_text(
        result if result else "I don't have that character in my database yet."
    )

async def jutsu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = " ".join(context.args).lower()

    if not name:
        await update.message.reply_text("Usage: /jutsu Rasengan")
        return

    result = JUTSU.get(name)

    await update.message.reply_text(
        result if result else "Jutsu not found in my database."
    )

QUIZ = [
    ("Who was the Fourth Hokage?", "Minato"),
    ("Which clan does Itachi belong to?", "Uchiha"),
    ("Who trained Naruto in Sage Mode?", "Jiraiya"),
    ("What is Hinata's dojutsu?", "Byakugan"),
]

async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question, answer = random.choice(QUIZ)
    context.user_data["quiz_answer"] = answer.lower()
    await update.message.reply_text("🍃 Naruto Quiz!\n\n" + question)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    text = update.message.text.lower().strip()

    if text in CHARACTERS:
        await update.message.reply_text(CHARACTERS[text])
        return

    if text in JUTSU:
        await update.message.reply_text(JUTSU[text])
        return

    if context.user_data.get("quiz_answer"):
        answer = context.user_data.pop("quiz_answer")
        if text == answer:
            await update.message.reply_text("Correct! 🍥")
        else:
            await update.message.reply_text(f"Incorrect! The answer was {answer.title()}.")
        return

    await update.message.reply_text(
        "I don't know that yet. Try /help or ask about a Naruto character or jutsu."
    )

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing.")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("character", character))
    app.add_handler(CommandHandler("jutsu", jutsu))
    app.add_handler(CommandHandler("quiz", quiz))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("HinataPA Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
