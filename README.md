
# BTC AI — Pro Edition

## محتویات
- **backend/**: FastAPI با آموزش هیبریدی (XGB + LSTM + Transformer + Stacking)، بک‌تست، نیوز/توییتر + سنجش احساسات، زمان‌بندی آموزش.
- **frontend/**: React (Router + Tailwind + Chart.js)، صفحه‌های Dashboard / Models / Backtest / News.
- **notebook/01_train_hybrid.ipynb**: نوت‌بوک کامل برای ساخت مدل‌ها قبل از اجرا.
- **docker-compose.yml**, **Dockerfile.backend**, **Dockerfile.frontend**.

---

## مرحله به مرحله اجرا (اول مدل‌ها، بعد اپ)

### 1) بک‌اند
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
# (اختیاری) .env را از .env.example کپی کن و کلیدهای NEWSAPI_KEY / TWITTER_BEARER را بگذار
```

### 2) ساخت مدل‌ها
**روش A — نوت‌بوک:**
```bash
# روت پروژه
jupyter notebook notebook/01_train_hybrid.ipynb
# سلول‌ها را به ترتیب اجرا کن؛ مدل‌ها در backend/models ذخیره می‌شوند
```

**روش B — API:**
```bash
uvicorn main:app --reload --port 8000  # داخل backend/
curl -X POST http://localhost:8000/api/train -H "Content-Type: application/json" -d '{"horizons":[1,5,10,30],"epochs":30,"batch_size":32,"hybrid":true}'
curl http://localhost:8000/models/list
```

### 3) اجرای بک‌اند
```bash
uvicorn main:app --reload --port 8000
```

### 4) اجرای فرانت‌اند
```bash
cd ../frontend
npm install
npm start
```

### 5) تست
- **Dashboard**: پیش‌بینی 1/5/10/30 روزه + قیمت زنده (WS).
- **Models**: آموزش/بازآموزی و مشاهده فایل‌های مدل.
- **Backtest**: بک‌تست استراتژی SMA/RSI، بازده، MaxDD و equity curve.
- **News**: اخبار با امتیاز احساسات (NEWSAPI_KEY لازم است).

---

## Docker
```bash
docker-compose up --build
```

## نکات
- اگر قیمت پیش‌بینی‌شده نامعقول شد، مطمئن شو `scaler.save` و افق درست بارگذاری می‌شود و مدل‌ها تازه آموزش دیده‌اند.
- برای داده CSV شخصی از `/api/upload` استفاده کن و سپس در پیش‌بینی `use_live=false` بده.
