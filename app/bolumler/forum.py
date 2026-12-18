"""
FORUM, ÜYELER ARASI MESAJLAR VE ŞİKAYET (üye tarafı)
====================================================

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/forum.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /forum/                          liste()  ->  templates/forum/forum_konulari.html
    /forum/yeni                      yeni()  ->  templates/forum/konu_ac.html
    /forum/<int:konu_id>             konu()  ->  templates/forum/konu_sayfasi.html
    /forum/yorum/<int:yorum_id>/sil  yorum_sil()  ->  (form işlemi)
    /mesajlar/                       gelen_kutusu()  ->  templates/forum/mesaj_kutusu.html
    /mesajlar/ilan/<int:ilan_id>     ilandan()  ->  (yönlendirme/dosya)
    /mesajlar/<int:kisi_id>          konusma()  ->  templates/forum/mesajlasma.html
    /sikayet/<tip>/<int:hedef_id>    form()  ->  templates/forum/sikayet_et.html
"""
from datetime import datetime

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app import db
from app.yardimcilar.bildirim import adminlere_bildir, bildir
from app.yardimcilar.guvenlik import bas_admin_mi, giris_gerekli
from app.yardimcilar.sabitler import ETIKETLER
from app.yardimcilar.sablon_araclari import sayfala


forum_bp = Blueprint("forum", __name__, url_prefix="/sohbet")

mesajlar_bp = Blueprint("mesajlar", __name__, url_prefix="/mesajlar")

sikayet_bp = Blueprint("sikayet", __name__, url_prefix="/sikayet")


# ======================================================================
# FORUM (/forum)
# ======================================================================


# Kullanıcıların kendi arasında sohbet ettiği bölüm. JavaScript kullanılmadığı için
# anlık sohbet yerine konu + yorum mantığıyla çalışır.
# Tüm yazılar herkese açıktır; adminler her şeyi görür, silebilir, konuyu kilitleyebilir.
# Uygunsuz içerik şikayet edilebilir (aşağıdaki ŞİKAYET kısmı).


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/forum/  [GET]
# HTML  : templates/forum/forum_konulari.html
# ----------------------------------------------------------------------
@forum_bp.route("/")
def liste():
    """Forum ana sayfası: konular (kategori filtresi ve arama ile)."""
    kategori = request.args.get("kategori", "")
    kelime = request.args.get("kelime", "").strip()
    kosullar, parametreler = ["1 = 1"], []
    if kategori in ETIKETLER["forum_kategori"]:
        kosullar.append("k.kategori = %s")
        parametreler.append(kategori)
    if kelime:
        kosullar.append("(k.baslik LIKE %s OR k.icerik LIKE %s)")
        parametreler += [f"%{kelime}%"] * 2
    sql = ("SELECT k.*, u.ad_soyad, (SELECT COUNT(*) FROM forum_yorumlari y WHERE y.konu_id = k.id) AS yorum_sayisi "
           "FROM forum_konulari k JOIN kullanicilar u ON u.id = k.kullanici_id WHERE "
           + " AND ".join(kosullar) + " ORDER BY k.son_hareket DESC, k.id DESC")
    sayfa = sayfala(db, sql, parametreler, request.args.get("sayfa", 1, type=int), adet=15)
    return render_template("forum/forum_konulari.html", sayfa=sayfa, kategori=kategori, kelime=kelime)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/forum/yeni  [GET, POST]
# HTML  : templates/forum/konu_ac.html
# ----------------------------------------------------------------------
@forum_bp.route("/yeni", methods=["GET", "POST"])
@giris_gerekli
def yeni():
    """Yeni forum konusu açma formu (sadece üyeler)."""
    f = request.form
    if request.method == "POST":
        baslik, icerik = f.get("baslik", "").strip(), f.get("icerik", "").strip()
        if f.get("kategori") not in ETIKETLER["forum_kategori"]:
            flash("Kategori seçin.", "hata")
        elif not 5 <= len(baslik) <= 150:
            flash("Başlık 5-150 karakter arasında olmalı.", "hata")
        elif len(icerik) < 10:
            flash("Mesajınız en az 10 karakter olmalı.", "hata")
        else:
            konu_id = db.calistir(
                "INSERT INTO forum_konulari (kullanici_id, kategori, baslik, icerik, son_hareket) "
                "VALUES (%s, %s, %s, %s, %s)", (g.kullanici["id"], f["kategori"], baslik, icerik, datetime.now()))
            flash("Konunuz açıldı.", "basari")
            return redirect(url_for("forum.konu", konu_id=konu_id))
    return render_template("forum/konu_ac.html", form=f)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/forum/<int:konu_id>  [GET, POST]
# HTML  : templates/forum/konu_sayfasi.html
# ----------------------------------------------------------------------
@forum_bp.route("/<int:konu_id>", methods=["GET", "POST"])
def konu(konu_id):
    """Konu sayfası: konu ve yorumlar. POST ile yeni yorum eklenir."""
    k = db.tek("SELECT k.*, u.ad_soyad FROM forum_konulari k JOIN kullanicilar u ON u.id = k.kullanici_id "
               "WHERE k.id = %s", (konu_id,))
    if not k:
        abort(404)
    if request.method == "POST":
        if not g.kullanici:
            return redirect(url_for("hesap.giris", sonraki=request.path))
        icerik = request.form.get("icerik", "").strip()
        if k["kilitli"]:
            flash("Bu konu yorumlara kapatılmış.", "uyari")
        elif len(icerik) < 2:
            flash("Yorum boş olamaz.", "hata")
        else:
            db.calistir("INSERT INTO forum_yorumlari (konu_id, kullanici_id, icerik) VALUES (%s, %s, %s)",
                        (konu_id, g.kullanici["id"], icerik))
            db.calistir("UPDATE forum_konulari SET son_hareket = %s WHERE id = %s", (datetime.now(), konu_id))
            flash("Yorumunuz eklendi.", "basari")
        return redirect(url_for("forum.konu", konu_id=konu_id) + "#yorumlar")
    yorumlar = db.hepsi("SELECT y.*, u.ad_soyad, u.rol FROM forum_yorumlari y JOIN kullanicilar u "
                        "ON u.id = y.kullanici_id WHERE y.konu_id = %s ORDER BY y.olusturma, y.id", (konu_id,))
    return render_template("forum/konu_sayfasi.html", konu=k, yorumlar=yorumlar)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/forum/yorum/<int:yorum_id>/sil  [POST]
# ----------------------------------------------------------------------
@forum_bp.route("/yorum/<int:yorum_id>/sil", methods=["POST"])
@giris_gerekli
def yorum_sil(yorum_id):
    """Kullanıcı kendi yorumunu silebilir (admin hepsini siler: aşağıdaki ADMİN kısmı)."""
    y = db.tek("SELECT * FROM forum_yorumlari WHERE id = %s", (yorum_id,))
    if not y:
        abort(404)
    if y["kullanici_id"] != g.kullanici["id"] and not bas_admin_mi():
        abort(403)
    db.calistir("DELETE FROM forum_yorumlari WHERE id = %s", (yorum_id,))
    flash("Yorum silindi.", "bilgi")
    return redirect(url_for("forum.konu", konu_id=y["konu_id"]))


# ======================================================================
# MESAJLAR (/mesajlar)
# ======================================================================


# Kayıp ilanlarında telefon numarası paylaşmak yerine kullanıcılar
# site içinden mesajlaşır. Mesajlar şikayet edilirse adminler inceleyebilir
# (kullanıcıya kayıt olurken bu bilgi verilir).


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/mesajlar/  [GET]
# HTML  : templates/forum/mesaj_kutusu.html
# ----------------------------------------------------------------------
@mesajlar_bp.route("/")
@giris_gerekli
def gelen_kutusu():
    """Kullanıcının konuşmalarının listesi."""
    ben = g.kullanici["id"]
    tum = db.hepsi(
        "SELECT m.*, CASE WHEN m.gonderen_id = %s THEN m.alici_id ELSE m.gonderen_id END AS kisi_id "
        "FROM mesajlar m WHERE m.gonderen_id = %s OR m.alici_id = %s ORDER BY m.olusturma DESC, m.id DESC",
        (ben, ben, ben))
    konusmalar = {}
    for m in tum:  # her kişiyle olan en son mesajı al
        if m["kisi_id"] not in konusmalar:
            konusmalar[m["kisi_id"]] = {"son": m, "okunmamis": 0}
        if m["alici_id"] == ben and not m["okundu"]:
            konusmalar[m["kisi_id"]]["okunmamis"] += 1
    kisiler = {}
    if konusmalar:
        yer = ", ".join(["%s"] * len(konusmalar))
        kisiler = {k["id"]: k for k in db.hepsi(
            f"SELECT id, ad_soyad FROM kullanicilar WHERE id IN ({yer})", tuple(konusmalar))}
    return render_template("forum/mesaj_kutusu.html", konusmalar=konusmalar, kisiler=kisiler)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/mesajlar/ilan/<int:ilan_id>  [GET]
# ----------------------------------------------------------------------
@mesajlar_bp.route("/ilan/<int:ilan_id>")
@giris_gerekli
def ilandan(ilan_id):
    """Kayıp ilanındaki "Mesaj gönder" butonu: ilan sahibiyle konuşmayı açar."""
    ilan = db.tek("SELECT id, kullanici_id FROM kayip_ilanlari WHERE id = %s AND durum IN ('yayinda', 'kavustu')",
                  (ilan_id,))
    if not ilan:
        abort(404)
    if ilan["kullanici_id"] == g.kullanici["id"]:
        flash("Bu sizin ilanınız.", "bilgi")
        return redirect(url_for("kayip.detay", ilan_id=ilan_id))
    return redirect(url_for("mesajlar.konusma", kisi_id=ilan["kullanici_id"], ilan=ilan_id))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/mesajlar/<int:kisi_id>  [GET, POST]
# HTML  : templates/forum/mesajlasma.html
# ----------------------------------------------------------------------
@mesajlar_bp.route("/<int:kisi_id>", methods=["GET", "POST"])
@giris_gerekli
def konusma(kisi_id):
    """İki kullanıcı arasındaki mesajlaşma sayfası. POST ile yeni mesaj gönderilir."""
    ben = g.kullanici["id"]
    kisi = db.tek("SELECT id, ad_soyad FROM kullanicilar WHERE id = %s", (kisi_id,))
    if not kisi or kisi_id == ben:
        abort(404)
    ilan_id = request.args.get("ilan", type=int)
    ilan = db.tek("SELECT id, baslik, tip FROM kayip_ilanlari WHERE id = %s", (ilan_id,)) if ilan_id else None

    if request.method == "POST":
        icerik = request.form.get("icerik", "").strip()
        if not icerik:
            flash("Mesaj boş olamaz.", "hata")
        elif len(icerik) > 2000:
            flash("Mesaj en fazla 2000 karakter olabilir.", "hata")
        else:
            db.calistir("INSERT INTO mesajlar (gonderen_id, alici_id, ilan_id, icerik) VALUES (%s, %s, %s, %s)",
                        (ben, kisi_id, ilan["id"] if ilan else None, icerik))
            bildir(kisi_id, f"{g.kullanici['ad_soyad']} size mesaj gönderdi",
                   url_for("mesajlar.konusma", kisi_id=ben))
        return redirect(url_for("mesajlar.konusma", kisi_id=kisi_id) + "#son")

    db.calistir("UPDATE mesajlar SET okundu = 1 WHERE gonderen_id = %s AND alici_id = %s AND okundu = 0",
                (kisi_id, ben))
    mesajlar = db.hepsi(
        "SELECT m.*, i.baslik AS ilan_baslik FROM mesajlar m LEFT JOIN kayip_ilanlari i ON i.id = m.ilan_id "
        "WHERE (m.gonderen_id = %s AND m.alici_id = %s) OR (m.gonderen_id = %s AND m.alici_id = %s) "
        "ORDER BY m.olusturma, m.id", (ben, kisi_id, kisi_id, ben))
    return render_template("forum/mesajlasma.html", kisi=kisi, mesajlar=mesajlar, ilan=ilan)


# ======================================================================
# ŞİKAYET (/sikayet)
# ======================================================================


# Kullanıcılar forum konusu, forum yorumu, kayıp ilanı veya mesajı şikayet edebilir.
# Şikayetler admin panelinde listelenir.


NEDENLER = ["Hakaret veya kaba dil", "Spam / reklam", "Sahte ilan veya yanıltıcı bilgi",
            "Hayvan satışı veya ticareti", "Kişisel bilgi paylaşımı", "Diğer"]


# hedef tipi -> (tablo, geri dönüş adresi üreten fonksiyon)
HEDEFLER = {
    "konu": ("forum_konulari", lambda h: url_for("forum.konu", konu_id=h["id"])),
    "yorum": ("forum_yorumlari", lambda h: url_for("forum.konu", konu_id=h["konu_id"])),
    "ilan": ("kayip_ilanlari", lambda h: url_for("kayip.detay", ilan_id=h["id"])),
    "mesaj": ("mesajlar", lambda h: url_for("mesajlar.gelen_kutusu")),
}


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/sikayet/<tip>/<int:hedef_id>  [GET, POST]
# HTML  : templates/forum/sikayet_et.html
# ----------------------------------------------------------------------
@sikayet_bp.route("/<tip>/<int:hedef_id>", methods=["GET", "POST"])
@giris_gerekli
def form(tip, hedef_id):
    """Şikayet formu: forum konusu, yorum, ilan ya da kullanıcı şikayet edilebilir."""
    if tip not in HEDEFLER:
        abort(404)
    tablo, geri = HEDEFLER[tip]
    hedef = db.tek(f"SELECT * FROM {tablo} WHERE id = %s", (hedef_id,))
    if not hedef:
        abort(404)
    if tip == "mesaj" and g.kullanici["id"] not in (hedef["gonderen_id"], hedef["alici_id"]):
        abort(403)

    if request.method == "POST":
        neden = request.form.get("neden", "")
        aciklama = request.form.get("aciklama", "").strip()
        if neden not in NEDENLER:
            flash("Bir neden seçin.", "hata")
        else:
            metin = f"{neden}: {aciklama}" if aciklama else neden
            db.calistir("INSERT INTO sikayetler (kullanici_id, hedef_tip, hedef_id, neden) VALUES (%s, %s, %s, %s)",
                        (g.kullanici["id"], tip, hedef_id, metin[:255]))
            adminlere_bildir("Yeni şikayet bildirimi", url_for("admin_forum.sikayetler"))
            flash("Şikayetiniz yöneticilere iletildi. Teşekkürler.", "basari")
            return redirect(geri(hedef))
    return render_template("forum/sikayet_et.html", tip=tip, hedef_id=hedef_id, nedenler=NEDENLER,
                           geri_adres=geri(hedef))
