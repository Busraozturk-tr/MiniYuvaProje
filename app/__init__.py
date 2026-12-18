"""
UYGULAMA KURULUMU
=================
Siteyi oluşturan tüm modüller (blueprint) burada bağlanır.
Sitenin bölümleri app/bolumler/ klasöründedir (Python kodu), sayfaların görünümü
templates/ klasöründedir (her sayfa ayrı .html dosyası). Hangi sayfa hangi dosyada: HARITA.md
"""
from datetime import date

from flask import Flask, g, redirect, render_template, request, session, url_for
from markupsafe import Markup

from config import Ayarlar


def create_app():
    """Flask uygulamasını oluşturur: ayarları yükler, modülleri bağlar, ortak kuralları tanımlar."""
    app = Flask(__name__)
    app.config.from_object(Ayarlar)

    from app import db
    from app.yardimcilar import guvenlik, sablon_araclari
    from app.yardimcilar.sabitler import ILLER, YAS_GRUPLARI, secenekler

    app.teardown_appcontext(db.kapat)
    sablon_araclari.filtreleri_kaydet(app)

    # --- Sitenin bölümleri (app/bolumler/ klasörü) ------------------------------
    # Her .py dosyası sitenin bir grup adresini (sayfasını) tanımlar. Sayfaların görünümü
    # (HTML) templates/ klasöründe. Hangi sayfa hangi dosyada: proje klasöründeki HARITA.md
    from app.bolumler import (admin, admin_bagislar, admin_bakim, admin_forum, admin_gonullu, admin_hayvanlar,
                              admin_kayip, admin_sahiplenme_basvurulari, admin_sohbet, admin_takipler, anasayfa,
                              bagis, bakim, barinaklar, forum, gonullu, hayvanlar, kayip, kurulum,
                              sahiplenme_basvurusu, sahiplenme_takibi, uyelik)

    MODULLER = [
        # Ziyaretçi ve üye sayfaları
        anasayfa.anasayfa_bp,                        # ana sayfa, hakkımızda, SSS, KVKK, mutlu sonlar
        uyelik.hesap_bp, uyelik.panel_bp,            # üye ol, giriş, üye paneli
        hayvanlar.hayvanlar_bp,                      # sahiplendirilecek hayvanlar
        sahiplenme_basvurusu.basvuru_bp,             # sahiplenme başvuru formu
        sahiplenme_takibi.takip_bp,                  # 4 haftalık takip, sertifika
        bagis.bagis_bp,                              # bağış (3 adımda kartla)
        kayip.kayip_bp,                              # kayıp ilanları
        forum.forum_bp, forum.mesajlar_bp, forum.sikayet_bp,
        gonullu.gecici_yuva_bp, gonullu.gonullu_bp,
        bakim.bakim_bp,                              # hayvan bakımı rehberi
        kurulum.kurulum_bp,                          # ilk kurulum
        # Admin paneli (adresleri /admin ile başlar)
        admin.admin_bp, admin.admin_kullanici_bp, admin.admin_rapor_bp,
        barinaklar.admin_kayit_bp, barinaklar.admin_onay_bp, barinaklar.admin_barinak_bp,
        admin_hayvanlar.admin_hayvan_bp,
        admin_sahiplenme_basvurulari.admin_basvuru_bp,
        admin_takipler.admin_takip_bp,
        admin_bagislar.admin_bagis_bp,
        admin_kayip.admin_kayip_bp,
        admin_forum.admin_forum_bp,
        admin_gonullu.admin_gy_bp,
        admin_bakim.admin_bakim_bp,
        admin_sohbet.admin_sohbet_bp,
    ]
    for modul in MODULLER:
        app.register_blueprint(modul)

    # --- Her istekten önce: kurulum kontrolü, CSRF, giriş yapan kullanıcı ---
    @app.before_request
    def istek_oncesi():
        """Her sayfa açılmadan önce çalışır: CSRF kontrolü, kurulum kontrolü ve giriş yapan kullanıcıyı g.kullanici'ya yükleme."""
        guvenlik.csrf_kontrol()
        g.kullanici = None
        # Tablolar ya da admin hesabı yoksa kurulum sayfasına yönlendir
        if request.endpoint not in ("kurulum.index", "static"):
            try:
                hazir = kurulum.kurulum_tamam_mi()
            except Exception:
                hazir = False
            if not hazir:
                return redirect(url_for("kurulum.index"))
        if request.endpoint == "kurulum.index":
            return None
        kullanici_id = session.get("kullanici_id")
        if kullanici_id:
            kullanici = db.tek("SELECT * FROM kullanicilar WHERE id = %s", (kullanici_id,))
            # Engellenen ya da onayı olmayan (barınak admini) hesaplar oturumdan çıkarılır
            if kullanici and not guvenlik.giris_engeli(kullanici):
                g.kullanici = kullanici
            else:
                session.pop("kullanici_id", None)

    # --- Tüm şablonlarda kullanılabilen değişkenler -------------------------
    @app.context_processor
    def sablon_degiskenleri():
        """Buradan dönen değişkenler TÜM HTML şablonlarında doğrudan kullanılabilir (site_adi, csrf, ILLER...)."""
        okunmamis_bildirim = okunmamis_mesaj = 0
        if g.get("kullanici"):
            okunmamis_bildirim = db.deger(
                "SELECT COUNT(*) AS adet FROM bildirimler WHERE kullanici_id = %s AND okundu = 0",
                (g.kullanici["id"],)) or 0
            okunmamis_mesaj = db.deger(
                "SELECT COUNT(*) AS adet FROM mesajlar WHERE alici_id = %s AND okundu = 0",
                (g.kullanici["id"],)) or 0

        def csrf():
            """Formların içine konan gizli güvenlik alanını üretir. Şablonda kullanımı: {{ csrf() }}"""
            return Markup(f'<input type="hidden" name="csrf_token" value="{guvenlik.csrf_anahtari()}">')

        def yan_bagis():
            """Sol menüdeki küçük bağış kartı için bu ayın toplam hedef durumu."""
            try:
                from app.bolumler.bagis import aylik_durum
                durumlar = aylik_durum()
                hedef = sum(d["hedef"] for d in durumlar)
                toplanan = sum(d["toplanan"] for d in durumlar)
                return {"hedef": hedef, "toplanan": toplanan,
                        "yuzde": min(100, round(toplanan * 100 / hedef)) if hedef else 0}
            except Exception:
                return None

        bekleyen_admin = okunmamis_sohbet = 0
        if guvenlik.bas_admin_mi():
            bekleyen_admin = db.deger("SELECT COUNT(*) AS a FROM kullanicilar WHERE rol = 'barinak_admin' "
                                      "AND admin_durum = 'onay_bekliyor'") or 0
        if guvenlik.admin_mi() and request.endpoint != "admin_sohbet.oda":
            try:
                okunmamis_sohbet = admin_sohbet.okunmamis_sayisi()
            except Exception:  # kurulum sırasında tablo henüz yoksa
                okunmamis_sohbet = 0

        return {
            "site_adi": app.config["SITE_ADI"],
            "admin_mi": guvenlik.admin_mi,          # şablonda: {% if admin_mi() %}
            "bas_admin_mi": guvenlik.bas_admin_mi,  # şablonda: {% if bas_admin_mi() %}
            "bekleyen_admin": bekleyen_admin,       # admin menüsündeki "Admin onayları" sayacı
            "okunmamis_sohbet": okunmamis_sohbet,   # admin menüsündeki "Admin sohbeti" sayacı
            "csrf": csrf,
            "csrf_anahtari": guvenlik.csrf_anahtari,
            "secenekler": secenekler,
            "ILLER": ILLER,
            "YAS_GRUPLARI": YAS_GRUPLARI,
            "bugun": date.today(),
            "okunmamis_bildirim": okunmamis_bildirim,
            "okunmamis_mesaj": okunmamis_mesaj,
            "yan_bagis": yan_bagis,
        }

    # --- Hata sayfaları -----------------------------------------------------
    @app.errorhandler(400)
    def hata_400(hata):
        """Hatalı istek (400) olunca hata.html sayfasını gösterir."""
        return render_template("hata.html", kod=400, mesaj=hata.description), 400

    @app.errorhandler(403)
    def hata_403(_):
        """Yetkisiz erişimde (403) hata.html sayfasını gösterir."""
        return render_template("hata.html", kod=403, mesaj="Bu sayfaya erişim yetkiniz yok."), 403

    @app.errorhandler(404)
    def hata_404(_):
        """Sayfa bulunamayınca (404) hata.html sayfasını gösterir."""
        return render_template("hata.html", kod=404, mesaj="Aradığınız sayfa bulunamadı."), 404

    @app.errorhandler(413)
    def hata_413(_):
        """Yüklenen dosya çok büyük olunca (413) hata.html sayfasını gösterir."""
        return render_template("hata.html", kod=413, mesaj="Yüklediğiniz dosyalar çok büyük (en fazla 16 MB)."), 413

    @app.errorhandler(500)
    def hata_500(_):
        """Beklenmeyen bir hata olunca (500) çirkin hata ekranı yerine hata.html sayfasını gösterir."""
        return render_template("hata.html", kod=500,
                               mesaj="Beklenmeyen bir hata oluştu. Lütfen biraz sonra tekrar deneyin."), 500

    return app
