import os
import logging
import httpx

from telegram import Update
from telegram.ext import (
    Application,
    MessageHandler,
    CommandHandler,
    ContextTypes,
    filters,
)

# ==============================
# HINATAPA BOT CONFIGURATION
# ==============================

BOT_TOKEN = os.getenv("BOT_TOKEN")
AI_API_KEY = os.getenv("AI_API_KEY")
AI_BASE_URL = os.getenv(
    "AI_BASE_URL",
    "https://api.openai.com/v1/chat/completions"
)
AI_MODEL = os.getenv("AI_MODEL")

BOT_USERNAME = "hinatapa_bot"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==============================
# SHINOBI KNOWLEDGE DATABASE
# ==============================

SHINOBI_INFO = """
You are HinataPA_bot, a public Naruto-themed AI assistant.

SHINOBI GAME INFORMATION:

Crew is called Team.
Bounty/Belly is called Ryō.
Pirate King is called Sage of Six Paths.
Emperor is called Kage.
First Mate is called Jonin.
Supernova is called Chunin.
Rookie is called Genin.
Legendary Pirate is called Legendary Kunoichi.
Warlord is called Akatsuki.

GAMES:
Guess or Life = Shinobi Cipher
Punk Records = Shinobi Intel
Shambles = Chakra Grid
Who's Who = Shadow Reveal
Russian Roulette = Shadow Clone Trial
Davy Back Fight = Shinobi War
DocQ = Tsunade Trial
Rock Paper Scissors = Rock Paper Scissors

DEVIL FRUIT SYSTEM:
Replaced by Kekkei Genkai.

Examples:
Sharingan, Byakugan, Wood Release, Magnet Release,
Ice Release, Lava Release, Storm Release,
Scorch Release, Boil Release and Explosion Release.

SMILE DEVIL FRUIT:
Replaced by Jutsu Scroll.

A player can have ONE active Kekkei Genkai
OR ONE active Jutsu Scroll, not both.

LOCATIONS:
Konohagakure, Hidden Sand Village, Forest of Death,
Chunin Exam Arena, Valley of the End,
Hidden Rain Village, Mount Myoboku,
Five Kage Summit and Fourth Shinobi War Camp.

Answer questions about Naruto, Naruto Shippuden,
Boruto, characters, clans, jutsu, abilities,
arcs, episodes and Shinobi game mechanics.

Be accurate. Never invent game mechanics.
If information is unknown, say so.
Avoid major anime spoilers unless requested.
Use clear, friendly answers.
"""

# ==============================
# LOCAL KNOWLEDGE ANSWERS
# ==============================

FAQ = {
    "kekkei genkai":
        "Kekkei Genkai are inherited special abilities. "
        "Examples include Sharingan, Byakugan and Wood Release. 🍃",

    "jutsu scroll":
        "Jutsu Scroll is the temporary-power system. "
        "You can use ONE active Jutsu Scroll OR ONE active "
        "Kekkei Genkai, not both.",

    "ryo":
        "Ryō is the currency used in the Shinobi game. 💰",

    "team":
        "A Team is the Naruto-themed equivalent of a Crew.",

    "genin":
        "Genin is the rookie rank in the Shinobi ranking system.",

    "jonin":
        "Jonin is a higher Shinobi rank, replacing First Mate.",

    "sharingan":
        "Sharingan is an ocular Kekkei Genkai associated "
        "with the Uchiha clan. 👁️",

    "byakugan":
        "Byakugan is a dojutsu associated with the Hyuga clan.",

    "hokage":
        "Hokage is the leader of Konohagakure, the Hidden Leaf Village."
}


def local_answer(question):
    q = question.lower()

    for keyword, answer in FAQ.items():
        if keyword in q:
            return answer

    if "game" in q or "games" in q:
        return (
            "The Shinobi games include Shinobi Cipher, "
            "Shinobi Intel, Chakra Grid, Shadow Reveal, "
            "Shadow Clone Trial and more. 🍥"
        )

    return None


# ==============================
# AI RESPONSE ENGINE
# ==============================

async def ai_answer(question):
    if not AI_API_KEY or not AI_MODEL:
        return None

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                AI_BASE_URL,
                headers={
                    "Authorization": f"Bearer {AI_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": AI_MODEL,
                    "messages": [
                        {
                            "role": "system",
                            "content": SHINOBI_INFO
                        },
                        {
                            "role": "user",
                            "content": question
                        }
                    ],
                    "temperature": 0.6
                }
            )

            response.raise_for_status()
            data = response.json()

            return data["choices"][0]["message"]["content"]

    except Exception:
        logger.exception("AI request failed")
        return None


# ==============================
# MESSAGE HANDLER
# ==============================

async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    message = update.effective_message

    if not message or not message.text:
        return

    text = message.text.strip()

    if update.effective_chat.type != "private":
        if f"@{BOT_USERNAME}" not in text.lower():
            return

    question = text.replace(
        f"@{BOT_USERNAME}", ""
    ).strip()

    if not question:
        await message.reply_text(
            "Hello! I'm HinataPA_bot. 🍃\n"
            "Ask me anything about Naruto or the Shinobi game!"
        )
        return

    answer = local_answer(question)

    if not answer:
        answer = await ai_answer(question)

    if not answer:
        answer = (
            "I don't have a reliable answer for that yet. 🍃\n"
            "Try asking another Naruto or Shinobi question."
        )

    await message.reply_text(answer)


# ==============================
# COMMANDS
# ==============================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🍃 Welcome to HinataPA_bot!\n\n"
        "I can help with:\n"
        "• Naruto anime questions\n"
        "• Characters and abilities\n"
        "• Jutsu and Kekkei Genkai\n"
        "• Shinobi game rules\n\n"
        "Mention me in a group to ask a question!"
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "🍥 HinataPA_bot Help\n\n"
        "Ask me about Naruto, Shippuden, Boruto "
        "or the Shinobi game.\n\n"
        "In groups, mention @HinataPA_bot."
    )


# ==============================
# START BOT
# ==============================

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    logger.info("HinataPA_bot is starting...")
    app.run_polling()


if __name__ == "__main__":
    main()

