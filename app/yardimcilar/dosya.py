"""
DOSYA YÜKLEME
=============
resim_kaydet : fotoğrafı kontrol eder, büyükse küçültür ve bir de önizleme (thumbnail) üretir.
belge_kaydet : veteriner belgesi gibi PDF/resim dosyalarını gizli klasöre kaydeder.

Dosya adları rastgele üretilir; kullanıcının verdiği isim diske yazılmaz.
"""
import os
import uuid

from flask import current_app
from PIL import Image, ImageOps, UnidentifiedImageError

BUYUK_BOYUT = (1600, 1600)
KUCUK_BOYUT = (480, 360)


class DosyaHatasi(Exception):
    pass


def _uzanti(dosya_adi):
    """Dosya adının uzantısını küçük harfle döndürür: "Foto.JPG" -> "jpg"."""
    return dosya_adi.rsplit(".", 1)[-1].lower() if "." in dosya_adi else ""


def secilen_dosyalar(request_files, alan_adi):
    """Formdan seçilmiş (boş olmayan) dosyaları döndürür."""
    return [d for d in request_files.getlist(alan_adi) if d and d.filename]


def resim_kaydet(dosya, alt_klasor):
    """
    Herkese açık klasöre (static/yuklemeler/<alt_klasor>) kaydeder.
    Döndürür: ("yuklemeler/hayvanlar/abc.jpg", "yuklemeler/hayvanlar/abc_k.jpg")
    """
    if _uzanti(dosya.filename) not in current_app.config["RESIM_UZANTILARI"]:
        raise DosyaHatasi(f"{dosya.filename}: sadece JPG, PNG veya WEBP yükleyebilirsiniz.")
    try:
        resim = Image.open(dosya.stream)
        resim = ImageOps.exif_transpose(resim)  # telefondan gelen yan fotoğrafları düzeltir
        resim = resim.convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise DosyaHatasi(f"{dosya.filename}: geçerli bir resim dosyası değil.")

    klasor = os.path.join(current_app.config["YUKLEME_KLASORU"], alt_klasor)
    os.makedirs(klasor, exist_ok=True)
    ad = uuid.uuid4().hex

    buyuk = resim.copy()
    buyuk.thumbnail(BUYUK_BOYUT)
    buyuk.save(os.path.join(klasor, ad + ".jpg"), "JPEG", quality=85)

    kucuk = ImageOps.fit(resim, KUCUK_BOYUT)
    kucuk.save(os.path.join(klasor, ad + "_k.jpg"), "JPEG", quality=80)

    return f"yuklemeler/{alt_klasor}/{ad}.jpg", f"yuklemeler/{alt_klasor}/{ad}_k.jpg"


def ozel_dosya_kaydet(dosya, alt_klasor, sadece_resim=False):
    """
    Gizli klasöre (ozel_dosyalar/<alt_klasor>) kaydeder. Bu dosyalara tarayıcıdan
    doğrudan ulaşılamaz; sadece yetki kontrolü yapan bir sayfa üzerinden açılır.
    Döndürür: ("takip/abc.jpg", "veteriner_raporu.pdf")
    """
    izinli = current_app.config["RESIM_UZANTILARI"] if sadece_resim else current_app.config["BELGE_UZANTILARI"]
    uzanti = _uzanti(dosya.filename)
    if uzanti not in izinli:
        izinli_metin = ", ".join(sorted(u.upper() for u in izinli))
        raise DosyaHatasi(f"{dosya.filename}: izin verilen türler {izinli_metin}.")

    klasor = os.path.join(current_app.config["OZEL_KLASOR"], alt_klasor)
    os.makedirs(klasor, exist_ok=True)

    if uzanti == "pdf":
        if dosya.stream.read(5) != b"%PDF-":
            raise DosyaHatasi(f"{dosya.filename}: geçerli bir PDF değil.")
        dosya.stream.seek(0)
        ad = uuid.uuid4().hex + ".pdf"
        dosya.save(os.path.join(klasor, ad))
    else:
        try:
            resim = ImageOps.exif_transpose(Image.open(dosya.stream)).convert("RGB")
        except (UnidentifiedImageError, OSError):
            raise DosyaHatasi(f"{dosya.filename}: geçerli bir resim dosyası değil.")
        resim.thumbnail(BUYUK_BOYUT)
        ad = uuid.uuid4().hex + ".jpg"
        resim.save(os.path.join(klasor, ad), "JPEG", quality=85)

    return f"{alt_klasor}/{ad}", dosya.filename[:250]


def herkese_acik_sil(*yollar):
    """static/ altındaki dosyaları siler (hayvan fotoğrafı silinince)."""
    for yol in yollar:
        if not yol:
            continue
        tam = os.path.join(current_app.static_folder, yol)
        if os.path.isfile(tam):
            os.remove(tam)
