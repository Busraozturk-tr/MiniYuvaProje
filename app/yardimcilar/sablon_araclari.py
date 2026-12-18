"""
ŞABLON ARAÇLARI
===============
HTML şablonlarında kullanılan filtreler ve sayfalama.

    {{ tarih_degeri | tarih }}         -> 05.11.2026
    {{ tarih_degeri | tarihsaat }}     -> 05.11.2026 16:30
    {{ 1250 | para }}                  -> 1.250 ₺
    {{ 26 | yas }}                     -> 2 yaş 2 ay
    {{ 'musait' | etiket('hayvan_durum') }} -> Yuva arıyor
    {{ 'musait' | rozet }}             -> rozet rengi (yesil, sari...)
    {{ metin | paragraf }}             -> bakım yazılarını HTML'e çevirir
"""
import math
from datetime import date, datetime

from markupsafe import Markup, escape

from app.yardimcilar.sabitler import ETIKETLER, ROZET_RENKLERI


def tarihe_cevir(deger):
    """Veritabanından gelen tarihi (metin ya da tarih) Python tarih nesnesine çevirir."""
    if deger is None or deger == "":
        return None
    if isinstance(deger, (datetime, date)):
        return deger
    metin = str(deger)
    for bicim in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d"):
        try:
            return datetime.strptime(metin, bicim)
        except ValueError:
            continue
    return None


def gunluk(deger):
    """datetime/date/metin -> date"""
    d = tarihe_cevir(deger)
    if d is None:
        return None
    return d.date() if isinstance(d, datetime) else d


def tarih(deger):
    """{{ x | tarih }} -> 05.11.2026"""
    d = tarihe_cevir(deger)
    return d.strftime("%d.%m.%Y") if d else "-"


def tarihsaat(deger):
    """{{ x | tarihsaat }} -> 05.11.2026 16:30"""
    d = tarihe_cevir(deger)
    if d is None:
        return "-"
    return d.strftime("%d.%m.%Y %H:%M") if isinstance(d, datetime) else d.strftime("%d.%m.%Y")


def para(deger):
    """{{ 1250 | para }} -> 1.250 ₺"""
    try:
        sayi = float(deger or 0)
    except (TypeError, ValueError):
        return "0 ₺"
    metin = f"{sayi:,.0f}".replace(",", ".")
    return f"{metin} ₺"


def yas(ay):
    """Ay cinsinden yaşı yazıya çevirir: 26 -> "2 yaş 2 ay"."""
    ay = int(ay or 0)
    if ay < 12:
        return f"{ay} aylık" if ay > 0 else "Yeni doğmuş"
    yil, kalan = divmod(ay, 12)
    return f"{yil} yaş {kalan} ay" if kalan else f"{yil} yaş"


def gun_farki(deger):
    """Bugünden kaç gün önce (pozitif) ya da sonra (negatif)."""
    d = gunluk(deger)
    return (date.today() - d).days if d else 0


def etiket(kod, grup):
    """Veritabanı kodunu Türkçe yazıya çevirir: 'musait' -> 'Yuva arıyor' (sabitler.py'deki ETIKETLER)."""
    if kod is None:
        return "-"
    return ETIKETLER.get(grup, {}).get(kod, kod)


def rozet(kod):
    """Durum koduna göre rozetin rengini verir (yesil, sari, kirmizi...)."""
    return ROZET_RENKLERI.get(kod, "gri")


def paragraf(metin):
    """Basit yazım kuralı: boş satır = paragraf, '## ' = başlık, '- ' = madde (art arda maddeler tek liste olur)."""
    if not metin:
        return ""
    html, maddeler = [], []

    def listeyi_kapat():
        """Biriken '- ' maddelerini tek bir <ul> listesi olarak HTML'e ekler."""
        if maddeler:
            html.append("<ul>" + "".join(f"<li>{escape(m)}</li>" for m in maddeler) + "</ul>")
            maddeler.clear()

    for blok in str(metin).replace("\r\n", "\n").split("\n\n"):
        for s in (s.strip() for s in blok.split("\n")):
            if not s:
                continue
            if s.startswith("- "):
                maddeler.append(s[2:])
                continue
            listeyi_kapat()
            html.append(f"<h2>{escape(s[3:])}</h2>" if s.startswith("## ") else f"<p>{escape(s)}</p>")
        listeyi_kapat()
    return Markup("\n".join(html))


def satir_sonu(metin):
    """Kullanıcı metnindeki satır sonlarını korur (güvenli şekilde)."""
    if not metin:
        return ""
    return Markup("<br>".join(escape(s) for s in str(metin).split("\n")))


def iban(deger):
    """IBAN'ı 4'erli gruplar halinde gösterir: TR120006... -> TR12 0006 ..."""
    if not deger:
        return ""
    temiz = str(deger).replace(" ", "").upper()
    return " ".join(temiz[i:i + 4] for i in range(0, len(temiz), 4))


def filtreleri_kaydet(app):
    """Yukarıdaki fonksiyonları şablonlarda | ile kullanılabilecek filtreler olarak tanıtır."""
    for ad, fonksiyon in {
        "tarih": tarih, "tarihsaat": tarihsaat, "para": para, "yas": yas,
        "etiket": etiket, "rozet": rozet, "paragraf": paragraf, "satir_sonu": satir_sonu,
        "gun_farki": gun_farki, "iban": iban,
    }.items():
        app.jinja_env.filters[ad] = fonksiyon


# ---------------------------------------------------------------------------
# SAYFALAMA
# ---------------------------------------------------------------------------
class Sayfa:
    def __init__(self, kayitlar, sayfa, toplam, adet):
        """Sayfalama bilgisi: bu sayfadaki kayıtlar, sayfa numarası, toplam kayıt ve toplam sayfa sayısı."""
        self.kayitlar = kayitlar
        self.sayfa = sayfa
        self.toplam = toplam
        self.toplam_sayfa = max(1, math.ceil(toplam / adet))


def sayfala(db, sql, parametreler, sayfa, adet=12):
    """
    sql: "SELECT ... FROM ... WHERE ..." (ORDER BY dahil, LIMIT hariç)
    Toplamı bulmak için sorguyu alt sorgu olarak sayar.
    """
    sayfa = max(1, sayfa)
    toplam = db.deger(f"SELECT COUNT(*) AS adet FROM ({sql}) AS alt", parametreler) or 0
    kayitlar = db.hepsi(f"{sql} LIMIT %s OFFSET %s", tuple(parametreler) + (adet, (sayfa - 1) * adet))
    return Sayfa(kayitlar, sayfa, toplam, adet)
