"""Tür sayfası kapakları (img/tur_kapaklari/<tur>.jpg).
Hayvanın yüzü kapağın sağ tarafında, fotoğraf büyütülmeden (net) durur;
kenarları aynı fotoğrafın bulanık haliyle yumuşakça birleşir. Çalıştırmak: venv/Scripts/python scripts/tur_kapaklari_olustur.py"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance

K = os.path.join(os.path.dirname(__file__), "..", "app", "static", "img")
CIKIS = os.path.join(K, "tur_kapaklari")
os.makedirs(CIKIS, exist_ok=True)

GEN, YUK = 1800, 560      # kapak boyutu (kapak kutusuyla aynı oranda)
ALAN_GEN = 1000           # sağda fotoğrafın durduğu alan
YUMUSAK = 90              # kenar geçişi (piksel)

# tür: (dosya, yüzün yatay konumu, yüzün dikey konumu)  0..1 arası
TURLER = {
    "balik": ("japon-baligi.jpeg", .40, .52),
    "kaplumbaga": ("su-kaplumbagasi.jpeg", .32, .45),
    "kedi": ("tekir.jpg", .50, .33),
    "kemirgen": ("cuce-hamster.jpeg", .55, .45),
    "kopek": ("melez-kopek.jpg", .50, .30),
    "kus": ("muhabbet-kusu.jpg", .55, .22),
    "surungen": ("leopar-geko.jpeg", .52, .55),
    "tavsan": ("hollanda-lop.jpeg", .52, .58),
}

for tur, (dosya, fx, fy) in TURLER.items():
    im = ImageOps.exif_transpose(Image.open(os.path.join(K, "irklar", dosya))).convert("RGB")
    w, h = im.size
    kw = w
    kh = min(h, int(kw / (ALAN_GEN / YUK) * 1.8))      # baş + gövdenin bir kısmı görünsün
    y0 = min(max(int(fy * h - kh * .4), 0), h - kh)     # yüz kırpılan alanın üst-ortasında
    parca = im.crop((0, y0, kw, y0 + kh))
    pg = int(kw * YUK / kh)
    if pg > ALAN_GEN:                                   # yatay fotoğraf: genişliğe sığdır
        parca = ImageOps.fit(parca, (ALAN_GEN, YUK), centering=(fx, .5)); pg = ALAN_GEN
    else:
        parca = parca.resize((pg, YUK), Image.LANCZOS)

    zemin = ImageOps.fit(im, (GEN, YUK), centering=(fx, fy)).filter(ImageFilter.GaussianBlur(45))
    zemin = ImageEnhance.Brightness(zemin).enhance(.88)

    maske = Image.new("L", (pg, YUK), 255)
    c = ImageDraw.Draw(maske)
    for i in range(YUMUSAK):
        v = int(255 * i / YUMUSAK)
        c.line([(i, 0), (i, YUK)], fill=v)
        c.line([(pg - 1 - i, 0), (pg - 1 - i, YUK)], fill=v)
    x = GEN - ALAN_GEN + (ALAN_GEN - pg) // 2
    zemin.paste(parca, (x, 0), maske)
    zemin.save(os.path.join(CIKIS, tur + ".jpg"), "JPEG", quality=88)
    print(tur, "tamam")
