---

### 2. `README.uz.md` (O‘zbekcha)
```markdown
<div align="center">

# 🔍 Link & Bug Checker (PRO)

**Saytlar va lokal papkalardagi 404 xatolar, singan havolalar hamda rasmlarni real tekshiruvchi ON/OFF skaner.**

🌐 **Til:** [🇬🇧 English](README.md) | **O‘zbekcha**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![Languages](https://img.shields.io/badge/Lang-UZB%20%7C%20ENG-EAB308?style=for-the-badge)](README.md)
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
