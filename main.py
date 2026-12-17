import json
import logging
import os
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from openai import AsyncOpenAI, OpenAIError
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)


load_dotenv()

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
AI_MODEL = os.getenv("AI_MODEL", "google/gemini-2.5-flash-lite:nitro").strip()
FAQ_PATH = Path(__file__).with_name("faq.json")


@dataclass(frozen=True)
class FAQEntry:
    questions: tuple[str, ...]
    answer: str


def normalize(text: str) -> str:
    text = re.sub(r"[^\w\s]", " ", text.casefold())
    return " ".join(text.split())


def load_faq() -> tuple[FAQEntry, ...]:
    try:
        raw_entries = json.loads(FAQ_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"FAQ faylini o‘qib bo‘lmadi: {error}") from error

    if not isinstance(raw_entries, list):
        raise SystemExit("faq.json ichida savol-javoblar ro‘yxati bo‘lishi kerak.")

    entries = []
    for index, raw_entry in enumerate(raw_entries, start=1):
        if not isinstance(raw_entry, dict):
            raise SystemExit(f"faq.json dagi {index}-element noto‘g‘ri.")

        questions = raw_entry.get("questions")
        answer = raw_entry.get("answer")
        if (
            not isinstance(questions, list)
            or not questions
            or not all(isinstance(question, str) for question in questions)
            or not isinstance(answer, str)
            or not answer.strip()
        ):
            raise SystemExit(f"faq.json dagi {index}-elementda savol yoki javob xato.")

        normalized_questions = tuple(
            normalize(question) for question in questions if normalize(question)
        )
        if not normalized_questions:
            raise SystemExit(f"faq.json dagi {index}-elementda savol bo‘sh.")
        entries.append(FAQEntry(normalized_questions, answer.strip()))

    return tuple(entries)


def find_answer(question: str, entries: tuple[FAQEntry, ...]) -> str | None:
    padded_question = f" {question} "
    for entry in entries:
        if any(f" {alias} " in padded_question for alias in entry.questions):
            return entry.answer
    return None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "Salom! Savolingizni yozing, men tayyor javoblar ichidan topib beraman."
        )


async def answer_question(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.message or not update.message.text:
        return

    logger.info("Received text message")
    question = normalize(update.message.text)
    faq = context.application.bot_data["faq"]
    answer = find_answer(question, faq)
    matched = answer is not None
    if not matched:
        await context.bot.send_chat_action(
            chat_id=update.message.chat_id,
            action=ChatAction.TYPING,
        )
        client = context.application.bot_data.get("openai_client")
        if client is None:
            answer = (
                "Bu savol FAQ’da yo‘q. AI javoblari uchun .env fayliga "
                "OPENROUTER_API_KEY kiriting."
            )
        else:
            try:
                response = await client.chat.completions.create(
                    model=AI_MODEL,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "Foydalanuvchiga uning tilida aniq va foydali javob ber. "
                                "Bilmagan yoki tekshira olmaydigan ma’lumotni to‘qima; "
                                "noaniqlik bo‘lsa, buni ochiq ayt."
                            ),
                        },
                        {"role": "user", "content": update.message.text},
                    ],
                    max_tokens=250,
                )
                answer = (response.choices[0].message.content or "").strip() or (
                    "Bu savolga hozir javob tayyorlay olmadim. Boshqacha so‘rab ko‘ring."
                )
            except OpenAIError as error:
                message = str(error).replace(OPENROUTER_API_KEY, "[redacted]")
                logger.error(
                    "OpenRouter request failed (%s): %s",
                    type(error).__name__,
                    message,
                )
                answer = (
                    "AI xizmatidan javob olishda muammo bo‘ldi. "
                    "OpenRouter kaliti va internet ulanishini tekshiring."
                )

    await update.message.reply_text(answer[:4000])
    logger.info("Reply sent; source: %s", "FAQ" if matched else "AI/fallback")


async def error_handler(
    _update: object, context: ContextTypes.DEFAULT_TYPE
) -> None:
    error = context.error
    if error is None:
        return

    message = str(error).replace(TELEGRAM_BOT_TOKEN, "[redacted]")
    logger.error("Telegram handler error (%s): %s", type(error).__name__, message)


def main() -> None:
    if not TELEGRAM_BOT_TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN qiymatini .env fayliga kiriting.")

    application = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .connect_timeout(30)
        .read_timeout(30)
        .write_timeout(30)
        .pool_timeout(30)
        .get_updates_read_timeout(30)
        .build()
    )
    application.bot_data["faq"] = load_faq()
    if OPENROUTER_API_KEY:
        application.bot_data["openai_client"] = AsyncOpenAI(
            api_key=OPENROUTER_API_KEY,
            base_url="https://openrouter.ai/api/v1",
        )
    else:
        logger.warning("OPENROUTER_API_KEY is not set; AI answers are disabled")
    application.add_handler(CommandHandler("start", start))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, answer_question)
    )
    application.add_error_handler(error_handler)
    logger.info("Bot started with %s FAQ entries", len(application.bot_data["faq"]))
    application.run_polling(bootstrap_retries=-1)


if __name__ == "__main__":
    main()