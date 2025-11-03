# Automated Re-Order Concierge (CSV + HITL) — Python implementation

این پروژه یک نسخه‌ی عملیاتی از **Automated Re-Order Concierge** است که:
- فایل موجودی را از مسیر ثابت `/data/inventory.csv` می‌خواند.
- هر ساعت موجودی‌ها را بررسی می‌کند.
- اگر موجودی کمتر از آستانه (`reorder_threshold`) باشد و آخرین بررسی بیش از ۲۴ ساعت قبل باشد، ایمیل تایید به صاحب (owner) ارسال می‌کند.
- صاحب با کلیک روی لینک **Confirm** یا **Reject** در ایمیل، تصمیم می‌گیرد. (لینک‌ها به یک سرور Flask محلی اشاره می‌کنند. برای دسترسی از بیرون، از ngrok یا میزبانی عمومی استفاده کنید.)
- در صورت **تأیید**، پروژه با کمک یک LLM (اگر `OPENAI_API_KEY` تنظیم شده باشد) یک پیش‌نویس سفارش خرید (PO) می‌سازد و آن را به ایمیل تامین‌کننده ارسال می‌کند؛ همچنین صاحب را CC می‌کند.
- در صورت **رد**، یادداشت در CSV ثبت می‌شود.

> مسیر ثابت CSV: `/data/inventory.csv` (یک نمونه `inventory_sample.csv` در پوشه‌ی پروژه وجود دارد — آن را به `/data/inventory.csv` منتقل کنید).

---

## فایل‌ها
- `main.py` — برنامه زمان‌بندی‌شده که هر ساعت اجرا می‌شود و وضعیت را بررسی می‌کند.
- `app.py` — سرور Flask برای دریافت کلیک‌های Confirm/Reject از ایمیل‌ها.
- `utils.py` — توابع مشترک (خواندن/نوشتن CSV، ارسال ایمیل، ساخت PO با LLM).
- `requirements.txt` — بسته‌های موردنیاز.
- `.env.example` — متغیرهای محیطی نمونه.
- `inventory_sample.csv` — نمونه‌ی فایل CSV (برای جایگزینی در `/data/inventory.csv`).

---

## نصب و راه‌اندازی (خلاصه)
1. Python 3.10+ نصب کنید.
2. محیط مجازی بسازید و فعال کنید:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux / macOS
   venv\Scripts\activate      # Windows
   pip install -r requirements.txt
   ```
3. متغیرهای محیطی را تنظیم کنید (می‌توانید از `.env.example` کپی کنید):
   - `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`
   - `OWNER_EMAIL` (ایمیلی که لینک تایید/رد به آن فرستاده می‌شود)
   - `FLASK_BASE_URL` (مثلاً `https://<your-domain>` یا ngrok url — برای لینک‌های ایمیل)
   - `OPENAI_API_KEY` (اختیاری؛ اگر تنظیم شود، از OpenAI برای نوشتن PO استفاده می‌شود)
4. فایل `inventory_sample.csv` را به `/data/inventory.csv` کپی کنید یا مسیر ثابت دیگری را در `utils.py` تغییر دهید.
5. راه‌اندازی Flask server (برای دریافت کلیک‌ها):
   ```bash
   export FLASK_APP=app.py
   flask run --host=0.0.0.0 --port=5000
   ```
   یا مستقیماً:
   ```bash
   python app.py
   ```
6. اجرای برنامه زمان‌بندی‌شده:
   ```bash
   python main.py
   ```
   (برای استفاده‌ی production، از systemd / docker / supervisor یا cron job استفاده کنید.)

---

## نکات امنیتی و عملیاتی
- اطلاعات SMTP و کلید OpenAI را در متغیر محیطی نگهدارید؛ در مخزن ذخیره نکنید.
- برای دریافت کلیک‌های ایمیلی از دامنه‌ی محلی، از tunneling (مثل ngrok) استفاده کنید و `FLASK_BASE_URL` را در env ست کنید.
- این پروژه برای نمایش و استفاده‌ی آزمایشی طراحی شده؛ قبل از استفاده در production بررسی امنیتی انجام دهید.
