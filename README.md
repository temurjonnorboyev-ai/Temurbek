# Temurbek

Bot avval `faq.json` faylidan tayyor javob qidiradi. Mos javob bo‘lmasa, `OPENROUTER_API_KEY` sozlanganida OpenRouter modeli javob beradi. Savol matni katta-kichik harf va tinish belgilaridan qat’i nazar moslashtiriladi.

`TELEGRAM_BOT_TOKEN` ni Telegram’da `@BotFather` orqali, `OPENROUTER_API_KEY` ni OpenRouter hisobingizdagi Keys sahifasidan oling. Ikkalasini ham `.env` fayliga kiriting. Standart model `google/gemini-2.5-flash-lite:nitro`.

`faq.json` namunasi:

```json
[
	{
		"questions": ["salom", "assalomu alaykum"],
		"answer": "Salom! Sizga qanday yordam beray?"
	}
]
```

Har bir elementda `questions` ro‘yxatidagi istalgan savolga bir xil `answer` qaytadi. FAQ’da mos javob bo‘lmasa, bot AI’dan javob so‘raydi.

## Windows’da ishga tushirish

Python 3.10 yoki yangiroq versiyasini o‘rnating. Loyiha papkasida PowerShell’ni ochib:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` faylini ochib `TELEGRAM_BOT_TOKEN` va `OPENROUTER_API_KEY` qiymatlarini kiriting. Kalitlarni hech qachon GitHub’ga yubormang. So‘ng:

```powershell
py main.py
```

Bot bilan Telegram’da `/start` buyrug‘i orqali boshlang. `faq.json` o‘zgargach, yangi javoblar kuchga kirishi uchun botni qayta ishga tushiring.
