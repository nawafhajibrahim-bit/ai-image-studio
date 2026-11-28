# 🎨 AI Image Studio — Local & Cloud (AMD / NVIDIA / Vulkan)

استوديو متكامل لتوليد الصور بالذكاء الاصطناعي محلياً على كارت الشاشة (عبر `stable-diffusion.cpp` + Vulkan/CUDA) أو عبر مزودي API مجانيين خارجيين، بواجهة ويب ثنائية اللغة (**العربية / English**).

A lightweight, cross-platform local & cloud AI image generation studio powered by `stable-diffusion.cpp` (Vulkan / CUDA) and FastAPI, with a bilingual **Arabic / English** Web UI.

---

## ✨ المميزات | Features

- **التعرف التلقائي على كارت الشاشة (Auto GPU Detection):** يدعم كروت **AMD** (بما فيها RX 580 عبر Vulkan) و **NVIDIA** (Vulkan / CUDA) ويضبط إعدادات الذاكرة تلقائياً (`--vae-tiling` و `--offload-to-cpu` للكروت 4GB).
- **مراقب أداء حي لكارت الشاشة (Live GPU Monitor):** يعرض نسبة الضغط (GPU Load)، الذاكرة (VRAM)، الحرارة، الطاقة، وتردد المعالج والذاكرة.
- **مدير النماذج المدمج (Built-in Model Manager):** تحميل النماذج المناسبة مباشرة من الواجهة مع شرح مختصر وحجم كل نموذج والذاكرة المطلوبة.
- **ترجمة الوصف تلقائياً (Arabic → English):** اكتب الوصف بالعربية وسيتم ترجمته تلقائياً إلى الإنجليزية قبل التوليد.
- **مزودو API خارجيون مجانيون + قابلية التوسعة:** يدعم **Pollinations.ai (Flux / Turbo)** مجاناً بدون مفتاح، و **Hugging Face**، وإمكانية إضافة أي API خارجي متوافق من الإعدادات.
- **تكبير الصور بالذكاء الاصطناعي (4x AI Upscale):** عبر `4x-UltraSharp` مع شريط تقدم وعداد زمني مباشر.
- **واجهة ثنائية اللغة (AR / EN):** تبديل فوري بين العربية (RTL) والإنجليزية (LTR).

---

## 🚀 التشغيل السريع | Quick Start

### Linux (Ubuntu / Debian)
1. أنشئ بيئة بايثون وثبت المتطلبات:
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```
2. ضع ملف `sd-cli` (مبني من `stable-diffusion.cpp` مع `-DSD_VULKAN=ON` أو `-DSD_CUDA=ON`) داخل مجلد `bin/`.
3. شغّل الواجهة:
   ```bash
   ./launch.sh
   ```
4. افتح المتصفح على `http://127.0.0.1:7860` وحمّل النموذج المناسب من قسم **📦 النماذج**.

### Windows
1. حمّل نسخة Windows (`vulkan` أو `cuda12`) من [stable-diffusion.cpp releases](https://github.com/leejet/stable-diffusion.cpp/releases) وضع `sd-cli.exe` داخل مجلد `bin\`.
2. شغّل `launch.bat`.

---

## 📁 هيكل المشروع | Project Structure

- `app.py` — خادم FastAPI ونقاط الـ API والبث المباشر (SSE).
- `gpu_utils.py` — التعرف التلقائي على كروت AMD و NVIDIA ومراقبة الأداء.
- `model_catalog.py` — كتالوج النماذج المحلية ومواصفاتها.
- `providers.py` — الترجمة من العربية للإنجليزية ومزودو الـ API الخارجيون.
- `static/index.html` — واجهة المستخدم ثنائية اللغة.
