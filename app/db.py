"""
VERİTABANI BAĞLANTISI
=====================
Tüm modüller veritabanına bu dosyadaki 4 fonksiyonla erişir:

    hepsi(sql, parametreler)    -> satır listesi (her satır bir sözlük)
    tek(sql, parametreler)      -> tek satır ya da None
    deger(sql, parametreler)    -> tek bir değer (ör. COUNT(*))
    calistir(sql, parametreler) -> INSERT/UPDATE/DELETE; eklenen kaydın id'sini döndürür

SQL içinde değerler için her zaman %s kullanılır (SQL injection'a karşı güvenli).
"""
import pymysql
import pymysql.cursors
from flask import current_app, g


def baglanti():
    """Bu istek için MySQL bağlantısını açar (açıksa aynısını kullanır). Veritabanı yoksa oluşturur."""
    if "db" not in g:
        ayar = current_app.config
        baglanti_ayari = dict(
            host=ayar["DB_HOST"],
            port=ayar["DB_PORT"],
            user=ayar["DB_KULLANICI"],
            password=ayar["DB_SIFRE"],
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True,
        )
        try:
            g.db = pymysql.connect(database=ayar["DB_ADI"], **baglanti_ayari)
        except pymysql.err.OperationalError as hata:
            if hata.args[0] != 1049:  # 1049 = veritabanı yok
                raise
            # Veritabanı hiç oluşturulmamışsa otomatik oluştur
            gecici = pymysql.connect(**baglanti_ayari)
            with gecici.cursor() as imlec:
                imlec.execute(f"CREATE DATABASE IF NOT EXISTS `{ayar['DB_ADI']}` "
                              "CHARACTER SET utf8mb4 COLLATE utf8mb4_turkish_ci")
            gecici.close()
            g.db = pymysql.connect(database=ayar["DB_ADI"], **baglanti_ayari)
    return g.db


def kapat(_hata=None):
    """İstek bitince veritabanı bağlantısını kapatır (Flask otomatik çağırır)."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def hepsi(sql, parametreler=()):
    """SELECT sorgusunun TÜM satırlarını liste olarak döndürür. Örnek: db.hepsi("SELECT * FROM hayvanlar")"""
    with baglanti().cursor() as imlec:
        imlec.execute(sql, parametreler)
        return list(imlec.fetchall())


def tek(sql, parametreler=()):
    """SELECT sorgusunun İLK satırını döndürür, satır yoksa None. Örnek: db.tek("... WHERE id = %s", (5,))"""
    with baglanti().cursor() as imlec:
        imlec.execute(sql, parametreler)
        return imlec.fetchone()


def deger(sql, parametreler=()):
    """Sorgunun ilk satırındaki ilk değeri döndürür (COUNT, SUM gibi tek sayı gereken yerlerde)."""
    satir = tek(sql, parametreler)
    if not satir:
        return None
    return list(satir.values())[0]


def calistir(sql, parametreler=()):
    """INSERT / UPDATE / DELETE çalıştırır ve kaydeder (commit). INSERT ise yeni kaydın id'sini döndürür."""
    with baglanti().cursor() as imlec:
        imlec.execute(sql, parametreler)
        return imlec.lastrowid
