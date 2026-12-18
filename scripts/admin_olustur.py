"""
Baş admin (site sahibi) hesabı oluşturur (ya da var olan bir hesabı baş admin yapar).
Barınak adminleri bu script ile değil, /admin/basvuru sayfasından başvurup baş admin onayıyla açılır.

Kullanım: proje klasöründe adres çubuğuna cmd yazıp Enter, sonra:
    venv\\Scripts\\python scripts\\admin_olustur.py
Şifreyi unuttuysanız aynı e-postayı yazıp yeni şifre belirleyin.
"""
import os
import sys
from getpass import getpass

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from werkzeug.security import generate_password_hash  # noqa: E402

from app import create_app  # noqa: E402
from app import db  # noqa: E402

app = create_app()

with app.app_context():
    print("=== Mini Yuva - Baş admin hesabı / şifre yenileme ===")
    adminler = db.hepsi("SELECT ad_soyad, email FROM kullanicilar WHERE rol = 'bas_admin' ORDER BY id")
    if adminler:
        print("Mevcut baş admin hesapları:")
        for a in adminler:
            print(f"  - {a['email']}  ({a['ad_soyad']})")
        print("Şifresini değiştirmek istediğiniz e-postayı yazın ya da yeni bir e-posta girin.\n")
    ad = input("Ad Soyad: ").strip()
    email = input("E-posta: ").strip().lower()
    sifre = getpass("Şifre (en az 8 karakter, yazarken görünmez): ")

    if not ad or not email or len(sifre) < 8:
        print("Hata: tüm alanlar zorunlu, şifre en az 8 karakter olmalı.")
        sys.exit(1)

    var_olan = db.tek("SELECT id FROM kullanicilar WHERE email = %s", (email,))
    if var_olan:
        db.calistir(
            "UPDATE kullanicilar SET rol = 'bas_admin', admin_durum = 'onaylandi', barinak_id = NULL, ad_soyad = %s, sifre_hash = %s WHERE id = %s",
            (ad, generate_password_hash(sifre), var_olan["id"]),
        )
        print("Hesabın şifresi güncellendi (hesap baş admin yetkisinde).")
    else:
        db.calistir(
            "INSERT INTO kullanicilar (ad_soyad, email, sifre_hash, rol, admin_durum, kvkk_onay) "
            "VALUES (%s, %s, %s, 'bas_admin', 'onaylandi', 1)",
            (ad, email, generate_password_hash(sifre)),
        )
        print("Baş admin hesabı oluşturuldu.")
    print("Giriş adresi: http://localhost/miniyuva/admin/giris")
