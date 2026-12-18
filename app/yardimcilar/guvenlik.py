"""
GÜVENLİK
========
Roller (kullanicilar.rol):
    kullanici       normal üye
    barinak_admin   yardımcı admin (barınak yetkilisi) - sadece KENDİ barınağını yönetir,
                    baş admin onaylamadan (admin_durum = 'onaylandi') giriş yapamaz
    bas_admin       baş admin (site sahibi) - her şeyi yönetir

- giris_gerekli     : sadece giriş yapmış kullanıcılar
- admin_gerekli     : baş admin + onaylı barınak adminleri
- bas_admin_gerekli : sadece baş admin
- barinak_kosulu()  : SQL'e eklenecek barınak filtresi (barınak admini sadece kendi barınağını görür)
- barinak_yetkisi() : bir kaydın barınağı başkasınınsa 403 verir
- CSRF koruması     : her POST formunda gizli bir anahtar kontrol edilir.
  Şablonlarda formun içine {{ csrf() }} yazmanız yeterli.
"""
import secrets
from functools import wraps

from flask import abort, flash, g, redirect, request, session, url_for


def giris_gerekli(fonksiyon):
    """Fonksiyonun üstüne @giris_gerekli yazılırsa o sayfa sadece giriş yapmış üyelere açılır."""
    @wraps(fonksiyon)
    def sarmal(*args, **kwargs):
        """Asıl sayfa fonksiyonundan önce yetkiyi kontrol eden iç fonksiyon."""
        if g.kullanici is None:
            flash("Bu sayfayı görmek için giriş yapmalısınız.", "uyari")
            return redirect(url_for("hesap.giris", sonraki=request.path))
        return fonksiyon(*args, **kwargs)
    return sarmal


ADMIN_ROLLERI = ("bas_admin", "barinak_admin")


def admin_mi(kullanici=None):
    """Kullanıcı panele girebilen bir admin mi? (baş admin ya da ONAYLI barınak admini)"""
    k = kullanici if kullanici is not None else g.get("kullanici")
    if not k or k["rol"] not in ADMIN_ROLLERI:
        return False
    return k["rol"] == "bas_admin" or k.get("admin_durum") == "onaylandi"


def giris_engeli(kullanici):
    """
    Hesap giriş yapamıyorsa nedenini (metin) döndürür, yapabiliyorsa None.
    Onay bekleyen ya da reddedilen barınak adminleri hiçbir yerden giriş yapamaz.
    """
    if kullanici["engelli"]:
        return f"Hesabınız engellenmiştir. Neden: {kullanici['engel_nedeni'] or 'Site kurallarının ihlali'}"
    if kullanici["rol"] == "barinak_admin":
        if kullanici.get("admin_durum") == "onay_bekliyor":
            return "Barınak admini başvurunuz henüz baş admin tarafından onaylanmadı. Onaylanınca e-posta ile bilgilendirileceksiniz."
        if kullanici.get("admin_durum") != "onaylandi":
            neden = kullanici.get("admin_red_nedeni") or "belirtilmedi"
            return f"Barınak admini başvurunuz reddedildi. Neden: {neden}"
    return None


def bas_admin_mi(kullanici=None):
    """Kullanıcı baş admin (site sahibi) mi?"""
    k = kullanici if kullanici is not None else g.get("kullanici")
    return bool(k) and k["rol"] == "bas_admin"


def admin_gerekli(fonksiyon):
    """Fonksiyonun üstüne @admin_gerekli yazılırsa o sayfa sadece adminlere (baş admin + onaylı barınak admini) açılır."""
    @wraps(fonksiyon)
    def sarmal(*args, **kwargs):
        """Asıl sayfa fonksiyonundan önce yetkiyi kontrol eden iç fonksiyon."""
        if g.kullanici is None:
            return redirect(url_for("admin.giris", sonraki=request.path))
        if not admin_mi():
            abort(403)
        return fonksiyon(*args, **kwargs)
    return sarmal


def bas_admin_gerekli(fonksiyon):
    """Fonksiyonun üstüne @bas_admin_gerekli yazılırsa o sayfa sadece baş admine açılır."""
    @wraps(fonksiyon)
    def sarmal(*args, **kwargs):
        """Asıl sayfa fonksiyonundan önce yetkiyi kontrol eden iç fonksiyon."""
        if g.kullanici is None:
            return redirect(url_for("admin.giris", sonraki=request.path))
        if not bas_admin_mi():
            abort(403)
        return fonksiyon(*args, **kwargs)
    return sarmal


def benim_barinagim():
    """Giriş yapan barınak admininin barınak id'si. Baş admin için None (tüm barınaklar)."""
    if bas_admin_mi():
        return None
    return g.kullanici["barinak_id"]


def barinak_kosulu(sutun="barinak_id"):
    """
    Sorgulara eklenecek barınak filtresi -> (sql_parcasi, parametreler)
      Baş admin     : ("1 = 1", [])                  -> hepsini görür
      Barınak admini: ("h.barinak_id = %s", [5])    -> sadece kendi barınağı
    Örnek:
        kosul, p = barinak_kosulu("h.barinak_id")
        db.hepsi(f"SELECT * FROM hayvanlar h WHERE {kosul}", p)
    """
    barinak_id = benim_barinagim()
    if barinak_id is None:
        return "1 = 1", []
    return f"{sutun} = %s", [barinak_id]


def barinak_yetkisi(barinak_id):
    """Kayıt başka bir barınağa aitse ve giriş yapan barınak admini ise 403 (yetkisiz) verir."""
    benim = benim_barinagim()
    if benim is not None and barinak_id != benim:
        abort(403)


def guvenli_hedef(hedef, varsayilan, on_ek="/"):
    """
    Formdan gelen 'geri dön' adresini kontrol eder: sadece site içine yönlendirir.
    Site localhost/miniyuva/ altında çalıştığı için adresin başına /miniyuva eklenir.
    """
    if hedef and hedef.startswith(on_ek) and not hedef.startswith("//"):
        kok = request.script_root  # ör. "/miniyuva"
        if kok and not hedef.startswith(kok + "/"):
            hedef = kok + hedef
        return hedef
    return varsayilan


def csrf_anahtari():
    """Oturuma özel CSRF anahtarını üretir (yoksa oluşturur). Formlar bu anahtarla gönderilir."""
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


# Dışarıdan (başka siteden) POST gelen adresler. Bunlarda CSRF anahtarı olamaz;
# güvenlik o sayfanın kendisinde sağlanır. Şu an böyle bir adres yok.
CSRF_MUAF = set()


def csrf_kontrol():
    """Her POST isteğinden önce çalışır (app/__init__.py içinde bağlandı)."""
    if request.method == "POST" and request.endpoint not in CSRF_MUAF:
        gelen = request.form.get("csrf_token", "")
        if not gelen or not secrets.compare_digest(gelen, session.get("_csrf", "")):
            abort(400, description="Form süresi doldu. Lütfen sayfayı yenileyip tekrar deneyin.")
