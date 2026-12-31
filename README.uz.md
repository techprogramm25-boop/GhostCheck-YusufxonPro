<div align="center">

# 🔍 Link & Bug Checker (PRO)

**Saytlar va lokal papkalardagi 404 xatolar, singan havolalar hamda rasmlarni real tekshiruvchi ON/OFF skaner.***

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![Languages](https://img.shields.io/badge/Lang-UZB%20%7C%20ENG-EAB308?style=for-the-badge)](#til-tanlovi--language-selection)
[![License](https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge)](#litsenziya)

</div>

---

## ✨ Imkoniyatlar

- **Real tekshiruv:** Saytdagi `<a>` havolalar va `<img>` rasmlarga parallel (`ThreadPoolExecutor`) so‘rov yuborib, `404` / `500` va ulanish xatolarini aniqlaydi.
- **Lokal papka skaneri:** URL o‘rniga bo‘sh qoldirilsa yoki `no` / `yoq` yozilsa, tanlangan papkadagi `.html` fayllarni tekshiradi.
- **Qat’iy ON/OFF boshqaruv:** Holat `state.json` da saqlanadi. `off.bat` bosilsa, keyingi `start.bat` ham ishlamaydi.
- **Ikki tilli interfeys (`1 = UZB`, `2 = ENG`):** Konsol, papka oynasi, Windows bildirishnomasi va `.txt` hisobot tanlangan tilda chiqadi.
- **Aqlli ogohlantirish:** Faqat xato topilganda Windows bildirishnoma chiqaradi va batafsil faylni `xatoalar/` papkasiga yozadi.

---

## 📁 Loyiha tuzilmasi

```text
link-checker/
├── start.bat     # Asosiy ishga tushirgich (ON/OFF + til + URL/papka)
├── on.bat        # Plaginni ON qiladi va ishga tushiradi
├── off.bat       # Plaginni OFF qiladi (keyingi start.bat ishlamaydi)
├── checker.py    # Asosiy skaner, parallel tekshiruv va hisobot moduli
├── state.json    # Saqlangan holat (enabled, lang) — avtomatik yaratiladi
└── xatoalar/     # Topilgan xatolar bo'yicha .txt hisobotlar
___________________________
🚀 Tezkor ishga tushirishRepozitoriyni yuklab oling (Code → Download ZIP) va arxivdan chiqaring.start.bat faylini ikki marta bosing (Python avtomatik aniqlanadi).Tilni tanlang: 1 (O‘zbekcha) yoki 2 (English).Tekshiriladigan sayt manzilini kiriting (masalan, https://example.com) yoki papka skaneri uchun bo‘sh qoldiring / yoq deb yozing.🎛️ Boshqaruv buyruqlariFayl / BuyruqVazifasistart.batHolatni tekshiradi, tilni so‘raydi va skanerni boshlaydioff.batPlaginni o‘chiradi (OFF); keyingi start.bat to‘xtaydion.batPlaginni qayta yoqadi (ON) va ishga tushiradi
_________________
📄 Hisobot namunasi (xatoalar/report_uz_*.txt)
Plaintext
=== LINK & BUG CHECKER HISOBOTI (UZ) ===
Obyekt: [https://example.com](https://example.com)
Vaqt: 2027-01-01T03:25:00
Jami xatolar: 2

Topilgan muammolar:
- [IMG] HTTP 404: [https://example.com/assets/logo.png](https://example.com/assets/logo.png)
- Bosh yoki yaroqsiz havola: #
________________
⚠️ Talablar va eslatma
OS: Windows 10 / 11

Python: 3.x (qo‘shimcha pip paketlar talab etilmaydi)

Faqat o‘zingizga tegishli yoki ruxsat berilgan sayt/papkalarni tekshiring.







Scan only websites and directories you own or have permission to test.
