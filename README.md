<p align="center">
  <img src="assets/icon.png" alt="Persian SRT Fixer Logo" width="120" height="120">
</p>

# Persian SRT Fixer & ASS Converter
**اصلاح‌کننده زیرنویس فارسی، مبدل ASS و ابزار Hardsub ویدیو**

**فارسی** | [English](README_EN.md)

---

یک ابزار جامع، هوشمند و کاربردی برای برطرف کردن مشکل به هم‌ریختگی حروف و کلمات انگلیسی/اعداد در زیرنویس‌های فارسی (مشکل BiDi / RTL)، تبدیل زیرنویس SRT به فرمت ASS با استایل سفارشی، و چسباندن (Hardsub / Burn-in) زیرنویس روی ویدیو با FFmpeg. این برنامه هم دارای **رابط کاربری گرافیکی (GUI)** و هم **محیط خط فرمان (CLI)** می‌باشد.

<p align="center">
  <img src="assets/screenshots/gui_main.png" alt="نمای کلی رابط کاربری Persian SRT Fixer" width="850">
</p>

---

## 🎯 هدف اصلی پروژه

در زیرنویس‌های فارسی SRT، کلمات انگلیسی، اعداد، یا علائم نگارشی اغلب در ابتدا یا انتهای خطوط به هم می‌ریزند یا جابه‌جا می‌شوند (به دلیل عدم پشتیبانی صحیح پلیرها از کاراکترهای راست‌به‌چپ و چپ‌به‌راست). 

**هدف اصلی این پروژه:**
1. **اصلاح مشکل جهت‌نمایی (BiDi Correction):** ایزوله‌سازی کلمات انگلیسی و اعداد با استفاده از کاراکترهای ویژه یونیکد (`RLI`, `LRI`, `PDI`) تا زیرنویس در اکثر پلیرها به شکل صحیح نمایش داده شود.
2. **تبدیل SRT به ASS (حل مشکل پلیرهایی مانند VLC):** برخی پلیرها (مانند VLC) ممکن است حتی فایل SRT اصلاح‌شده را هم به درستی رندر نکرده و مجدداً دچار به هم‌ریختگی کنند. خروجی فرمت Advanced SubStation Alpha (`.ass`) برای این مواقع طراحی شده است؛ زیرا فرمت ASS ساختار رندرینگ مستقل دارد و تضمین می‌کند زیرنویس در تمامی پلیرها **حتماً و بدون هیچ مشکلی** به همراه استایل سفارشی (فونت، رنگ، حاشیه، کادر پس‌زمینه و موقعیت) به درستی نمایش داده شود.
3. **چسباندن زیرنویس روی ویدیو (Hardsub / Burn-in):** چسباندن زیرنویس اصلاح‌شده روی ویدیوهای MP4/MKV با کیفیت بالا از طریق FFmpeg.

---

## 📦 پیش‌نیازها و نحوه نصب

### ۱. پیش‌نیازهای سیستمی
* **پایتون:** نسخه 3.8 یا بالاتر
* **FFmpeg (اختیاری - جهت چسباندن زیرنویس به ویدیو):**
  * در لینوکس (اوبونتو/دبیان): `sudo apt install ffmpeg`
  * در مک (Homebrew): `brew install ffmpeg`
  * در ویندوز: دانلود از وب‌سایت رسمی FFmpeg و افزودن به PATH سیستم.

### ۲. نصب کتابخانه‌های پایتون

مخزن را کلون کرده و کتابخانه‌های مورد نیاز را نصب کنید:

```bash
git clone https://github.com/your-username/persian-srt-fixer.git
cd persian-srt-fixer
pip install -r requirements.txt
```

> **نکته برای کاربران لینوکس:** در صورتی که `tkinter` روی پایتون شما نصب نیست، دستور زیر را اجرا کنید:
> ```bash
> sudo apt install python3-tk
> ```

---

## 🏗️ ساختار ماژولار پروژه (Project Architecture)

کدهای این پروژه جهت خوانایی و نگهداری آسان‌تر به صورت ماژولار تفکیک شده‌اند:

- `core.py`: توابع پردازش اصلی زیرنویس، تصحیح BiDi و تبدیل ASS
- `cli.py`: مدیریت آرگومان‌ها و اجرای حالت خط فرمان (CLI)
- `gui.py`: رابط کاربری گرافیکی Tkinter و رویدادهای Drag & Drop
- `help_dialog.py`: پنجره راهنمای دو زبانه (فارسی/انگلیسی)
- `main.py`: نقطه ورود برنامه (Entry Point) و Re-export توابع اصلی
- `test_core.py`: تست‌های واحد (Unit Tests) جهت بررسی صحت عملکرد توابع اصلی

### 🧪 اجرای تست‌های واحد (Unit Tests)

برای اطمینان از صحت عملکرد توابع پردازشی می‌توانید دستور زیر را اجرا کنید:

```bash
python3 -m unittest test_core.py
```

---

## 🖥️ نحوه استفاده در محیط گرافیکی (GUI Mode)

برای اجرای برنامه در حالت گرافیکی کافیست دستور زیر را اجرا کنید:

```bash
python3 main.py
```
*(یا `python3 main.py --gui`)*

<p align="center">
  <img src="assets/screenshots/gui_main.png" alt="محیط اصلی نرم‌افزار" width="850">
</p>

### 🔍 راهنمای بخش‌ها و دکمه‌های محیط GUI

| بخش / دکمه | توضیح عملکرد |
| :--- | :--- |
| **1. Select Files** | بخش انتخاب فایل‌ها. پشتیبانی کامل از **Drag & Drop** (کشیدن و رها کردن فایل SRT یا ویدیو روی پنجره). |
| **دکمه Browse (SRT)** | انتخاب فایل زیرنویس ورودی با پسوند `.srt`. |
| **دکمه Browse (Video)** | انتخاب فایل ویدیویی ورودی با پسوندهای `.mp4`, `.mkv`, `.avi` و غیره. |
| **2. Subtitle Settings** | تنظیمات ظاهری زیرنویس برای خروجی ASS و چسباندن به ویدیو. |
| **Font Name** | نام فونت مورد نظر (پیش‌فرض: `Vazirmatn`). |
| **Font Size** | اندازه فونت زیرنویس. |
| **Position** | موقعیت قرارگیری زیرنویس (`Bottom Center`, `Top Center`, `Bottom Left`, `Bottom Right`). |
| **Style Type** | نوع حاشیه: `Outline` (دورخط) یا `Box` (کادر مستطیلی پس‌زمینه). |
| **Text Color** | انتخاب رنگ متن اصلی زیرنویس (با ابزار Color Picker). |
| **Outline Color** | انتخاب رنگ دورخط زیرنویس. |
| **Box Color** | انتخاب رنگ کادر پس‌زمینه زیرنویس. |
| **Outline / Shadow** | تعیین میزان ضخامت دورخط (سمت چپ) و میزان سایه (سمت راست). |
| **3. Subtitle Live Preview** | پیش‌نمایش زنده و آنی تغییرات رنگ، فونت، حاشیه و کادر بر روی متن نمونه. |
| **دکمه Fix SRT** | اصلاح مشکل BiDi زیرنویس و ذخیره آن به عنوان یک فایل جدید `.srt`. |
| **دکمه Export ASS** | تبدیل فایل SRT به `.ass` همراه با اعمال تمام تنظیمات ظاهری انتخابی. |
| **دکمه Burn-in Video** | چسباندن زیرنویس اصلاح‌شده با استایل مشخص شده روی ویدیو از طریق FFmpeg. |
| **دکمه Help / راهنما** | باز کردن پنجره راهنمای کاربر به همراه سوئیچ زبان (فارسی/انگلیسی) و دکمه باز کردن راهنمای تصویری کاملاً راست‌به‌چپ (`help_guide.html`) در مرورگر. |

### 📖 پنجره راهنمای داخلی برنامه (Help Dialog)

با کلیک بر روی دکمه **Help** در محیط گرافیکی، پنجره راهنمای تعاملی و دو زبانه نمایش داده می‌شود:

<p align="center">
  <img src="assets/screenshots/gui_help.png" alt="پنجره راهنمای برنامه" width="750">
</p>

---


## 💻 نحوه استفاده در محیط خط فرمان (CLI Mode)

این برنامه قابلیت اجرا در خط فرمان را بدون نیاز به باز شدن پنجره گرافیکی داراست؛ مناسب برای اسکریپت‌ها و اتوماسیون.

### ⚙️ لیست سوئیچ‌ها و آرگومان‌های CLI

```text
--srt PATH           مسیر فایل SRT ورودی (اجباری)
--video PATH         مسیر فایل ویدیویی ورودی (اجباری برای --burn)
--fix-srt            اصلاح مشکل BiDi فایل SRT و ذخیره فایل SRT جدید
--ass                تبدیل فایل SRT به فرمت ASS با استایل دلخواه
--burn               چسباندن زیرنویس روی ویدیو (نیازمند FFmpeg)
-o, --output PATH    مسیر فایل خروجی (اختیاری)

تنظیمات استایل:
--font FONT_NAME     نام فونت (پیش‌فرض: Vazirmatn)
--size SIZE          اندازه فونت (پیش‌فرض: 24)
--text-color HEX     رنگ متن به فرمت Hex (پیش‌فرض: #FFFF00)
--outline-color HEX  رنگ دورخط به فرمت Hex (پیش‌فرض: #000000)
--box-color HEX      رنگ کادر پس‌زمینه به فرمت Hex (پیش‌فرض: #000000)
--style-type TYPE    نوع استایل: outline یا box (پیش‌فرض: outline)
--outline-width N    ضخامت دورخط (پیش‌فرض: 2)
--shadow N           اندازه سایه (پیش‌فرض: 1)
--align ALIGN        موقعیت قرارگیری (bottom-center, top-center, bottom-left, bottom-right)
```

---

### 💡 مثال‌های کاربردی CLI

#### ۱. اصلاح جهت و به‌هم‌ریختگی فایل SRT:
```bash
python3 main.py --srt input.srt --fix-srt
```
*(فایل خروجی با نام `input_fixed.srt` ذخیره می‌شود)*

#### ۲. تبدیل SRT به فرمت ASS با فونت و رنگ سفارشی:
```bash
python3 main.py --srt input.srt --ass --font "Vazirmatn" --size 28 --text-color "#FFFF00" --outline-color "#000000"
```

#### ۳. چسباندن زیرنویس با کادر مشکی (Box) روی ویدیو:
```bash
python3 main.py --srt input.srt --video movie.mp4 --burn --style-type box --box-color "#000000" --text-color "#FFFFFF"
```

#### ۴. تعیین مسیر خروجی دلخواه:
```bash
python3 main.py --srt input.srt --fix-srt -o /path/to/output_subtitle.srt
```

---

## 🔄 جدول تطبیق دکمه‌ها و گزینه‌های GUI با دستورات CLI

| ویژگی / عملکرد | گزینه در GUI | دستور متناظر در CLI |
| :--- | :--- | :--- |
| انتخاب فایل SRT | دکمه Browse / Drag & Drop | `--srt path/to/file.srt` |
| انتخاب فایل ویدیو | دکمه Browse / Drag & Drop | `--video path/to/video.mp4` |
| اصلاح زیرنویس SRT | دکمه **Fix SRT** | `--fix-srt` |
| خروجی فرمت ASS | دکمه **Export ASS** | `--ass` |
| چسباندن روی ویدیو | دکمه **Burn-in Video** | `--burn` |
| نام فونت | فیلد Font Name | `--font "نام فونت"` |
| اندازه فونت | فیلد Font Size | `--size 24` |
| رنگ متن | رنگ‌سنج Text Color | `--text-color "#HEX"` |
| رنگ دورخط | رنگ‌سنج Outline Color | `--outline-color "#HEX"` |
| رنگ کادر پس‌زمینه | رنگ‌سنج Box Color | `--box-color "#HEX"` |
| نوع حاشیه | رادیو دکمه Outline / Box | `--style-type outline` یا `--style-type box` |
| ضخامت دورخط / سایه | فیلدهای Outline / Shadow | `--outline-width 2` / `--shadow 1` |
| موقعیت زیرنویس | منوی کشویی Position | `--align bottom-center` |

---

## 🛠️ ساخت فایل اجرایی (Executable) به صورت لوکال

اگر می‌خواهید برنامه را به یک فایل اجرایی مستقل (بدون نیاز به نصب پایتون توسط کاربر نهایی) تبدیل کنید، می‌توانید با استفاده از **PyInstaller** در سیستم‌عامل خود اقدام به ساخت فایل کنید.

> **نکته:** ابزار PyInstaller فایل اجرایی را برای همان سیستم‌عاملی که دستور روی آن اجرا می‌شود خروجی می‌دهد (مثلاً برای ساخت فایل `.exe` ویندوز، باید دستور در محیط ویندوز اجرا شود).

### ۱. نصب PyInstaller
ابتدا ابزار PyInstaller را نصب کنید:
```bash
pip install pyinstaller
```

### ۲. دستور ساخت در سیستم‌عامل‌های مختلف

#### 🪟 ویندوز (Windows)
در محیط Command Prompt یا PowerShell ویندوز:
```cmd
pyinstaller --noconfirm --onefile --windowed --collect-all tkinterdnd2 --name "persian-srt-fixer-win" main.py
```
*فایل خروجی: `dist/persian-srt-fixer-win.exe`*

#### 🍏 مک (macOS)
در محیط Terminal مک:
```bash
pyinstaller --noconfirm --onefile --windowed --collect-all tkinterdnd2 --name "persian-srt-fixer-mac" main.py
```
*فایل خروجی: `dist/persian-srt-fixer-mac`*

#### 🐧 لینوکس (Linux - Ubuntu/Debian/...)
در محیط Terminal لینوکس:
```bash
# اطمینان از نصب بودن tkinter
sudo apt install python3-tk

pyinstaller --noconfirm --onefile --windowed --collect-all tkinterdnd2 --name "persian-srt-fixer-linux" main.py
```
*فایل خروجی: `dist/persian-srt-fixer-linux`*

---

## 📜 پروانه (License)

این پروژه تحت پروانه MIT منتشر شده است.
