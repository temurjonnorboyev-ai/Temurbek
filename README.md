# Telegram savol-javob boti (AI ishlatmaydi)

Bot javoblarni internetdagi AI xizmatiga yubormaydi. Javoblar `faq.json` faylidagi tayyor savollardan topiladi. Savol matni katta-kichik harf va tinish belgilaridan qat’i nazar moslashtiriladi; yangi javoblarni shu faylga qo‘shing.

Kerak bo‘ladigan yagona kalit: `TELEGRAM_BOT_TOKEN`. Uni Telegram’da `@BotFather` orqali oling va `.env` fayliga kiriting.

`faq.json` namunasi:

```json
[
	{
		"questions": ["salom", "assalomu alaykum"],
		"answer": "Salom! Sizga qanday yordam beray?"
	}
]
```

Har bir elementda `questions` ro‘yxatidagi istalgan savolga bir xil `answer` qaytadi. Mos savol topilmasa, bot tayyor javobi yo‘qligini bildiradi.

## Windows’da ishga tushirish

Python 3.10 yoki yangiroq versiyasini o‘rnating. Loyiha papkasida PowerShell’ni ochib:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` faylini ochib `TELEGRAM_BOT_TOKEN` qiymatini kiriting. So‘ng:

```powershell
py main.py
```

Bot bilan Telegram’da `/start` buyrug‘i orqali boshlang. `faq.json` o‘zgargach, yangi javoblar kuchga kirishi uchun botni qayta ishga tushiring.