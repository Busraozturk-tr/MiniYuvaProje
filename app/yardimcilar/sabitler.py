"""
SABİT LİSTELER VE ETİKETLER
===========================
Veritabanında kısa kodlar tutulur (ör. 'musait'), ekranda bu dosyadaki
Türkçe karşılıkları gösterilir. Yeni bir seçenek eklemek için sadece
buradaki listeye ekleme yapmanız yeterli.

Şablonlarda kullanım:  {{ hayvan.durum | etiket('hayvan_durum') }}
"""

ETIKETLER = {
    "tur": {"kedi": "Kedi", "kopek": "Köpek", "kus": "Kuş", "tavsan": "Tavşan", "diger": "Diğer"},
    "cinsiyet": {"disi": "Dişi", "erkek": "Erkek", "bilinmiyor": "Bilinmiyor"},
    "boyut": {"kucuk": "Küçük", "orta": "Orta", "buyuk": "Büyük"},
    "seviye": {"dusuk": "Düşük", "orta": "Orta", "yuksek": "Yüksek"},
    "uyum": {"evet": "Uyumlu", "hayir": "Uyumlu değil", "bilinmiyor": "Bilinmiyor"},
    "hayvan_durum": {
        "musait": "Yuva arıyor",
        "surecte": "Başvuru sürecinde",
        "sahiplenildi": "Sahiplenildi",
        "gecici_yuvada": "Geçici yuvada",
        "pasif": "Yayında değil",
    },
    "basvuru_durum": {
        "beklemede": "Beklemede",
        "inceleniyor": "İnceleniyor",
        "onaylandi": "Onaylandı",
        "reddedildi": "Reddedildi",
        "iptal": "İptal edildi",
    },
    "ev_tipi": {"daire": "Apartman dairesi", "bahceli": "Bahçeli ev", "mustakil": "Müstakil ev", "diger": "Diğer"},
    "ev_sahibi_izni": {"kendi_evim": "Ev benim", "izin_var": "Ev sahibi izin veriyor", "bilmiyorum": "Henüz sormadım"},
    "sahiplendirme_durum": {"takipte": "Takip sürüyor", "tamamlandi": "Tamamlandı", "basarisiz": "Olumsuz sonuçlandı"},
    "takip_durum": {"bekliyor": "Yükleme bekleniyor", "gonderildi": "Değerlendirme bekliyor", "degerlendirildi": "Değerlendirildi"},
    "degerlendirme": {"iyi": "İyi", "takip_gerekli": "Takip gerekli", "endise": "Endişe var"},
    "genel_durum": {"cok_iyi": "Çok iyi", "iyi": "İyi", "orta": "Orta", "sorunlu": "Sorun yaşıyoruz"},
    "saglik_tur": {"asi": "Aşı", "kontrol": "Kontrol", "tedavi": "Tedavi", "kisirlastirma": "Kısırlaştırma", "diger": "Diğer"},
    "bagis_kategori": {"barinak": "Barınak", "mama": "Mama", "veteriner": "Veteriner"},
    "bagis_durum": {"odendi": "Ödendi", "iptal": "İptal", "beklemede": "Bekliyor"},
    "odeme_yontemi": {"kart": "Kart"},
    "oncelik": {"yuksek": "Acil", "orta": "Orta", "dusuk": "Düşük"},
    "ilan_tip": {"kayip": "Kayıp", "bulundu": "Bulundu"},
    "ilan_durum": {
        "onay_bekliyor": "Onay bekliyor",
        "yayinda": "Yayında",
        "reddedildi": "Kaldırıldı",
        "kavustu": "Kavuştu",
        "arsiv": "Arşivde",
    },
    "forum_kategori": {
        "genel": "Genel sohbet",
        "saglik": "Sağlık",
        "beslenme": "Beslenme",
        "egitim": "Eğitim ve davranış",
        "deneyim": "Sahiplenme deneyimleri",
        "kayip": "Kayıp ve bulunan",
    },
    "sikayet_tip": {"konu": "Forum konusu", "yorum": "Forum yorumu", "ilan": "Kayıp ilanı", "mesaj": "Mesaj"},
    "sikayet_durum": {"acik": "Açık", "kapandi": "Kapandı"},
    "basit_durum": {"beklemede": "Beklemede", "onaylandi": "Onaylandı", "reddedildi": "Reddedildi"},
    "bakim_kategori": {"genel": "Genel", "kedi": "Kedi", "kopek": "Köpek", "kus": "Kuş", "tavsan": "Tavşan",
                       "kemirgen": "Kemirgenler", "surungen": "Sürüngenler", "balik": "Balıklar",
                       "kaplumbaga": "Kaplumbağalar"},
    "gonullu_alan": {
        "yuruyus": "Köpek gezdirme",
        "temizlik": "Barınak temizliği",
        "etkinlik": "Etkinlik ve stant",
        "fotograf": "Fotoğraf çekimi",
        "nakil": "Veterinere taşıma",
        "sosyal": "Sosyal medya",
    },
    "gun": {
        "pzt": "Pazartesi", "sal": "Salı", "car": "Çarşamba", "per": "Perşembe",
        "cum": "Cuma", "cmt": "Cumartesi", "paz": "Pazar",
    },
    "rol": {"kullanici": "Kullanıcı", "barinak_admin": "Barınak admini", "bas_admin": "Baş admin"},
    "admin_durum": {"onay_bekliyor": "Onay bekliyor", "onaylandi": "Onaylandı", "reddedildi": "Reddedildi"},
    "barinak_durum": {"onay_bekliyor": "Onay bekliyor", "aktif": "Aktif", "pasif": "Pasif", "reddedildi": "Reddedildi"},
    "islem_tur": {"ekleme": "Ekleme", "guncelleme": "Güncelleme", "silme": "Silme", "onay": "Onay / red", "diger": "Diğer"},
}

# Durumlara göre rozet rengi (CSS'teki .rozet--yesil gibi sınıflar)
ROZET_RENKLERI = {
    "musait": "yesil", "surecte": "sari", "sahiplenildi": "mavi", "gecici_yuvada": "mor", "pasif": "gri",
    "beklemede": "sari", "inceleniyor": "mavi", "onaylandi": "yesil", "reddedildi": "kirmizi", "iptal": "gri",
    "takipte": "mavi", "tamamlandi": "yesil", "basarisiz": "kirmizi",
    "bekliyor": "sari", "gonderildi": "mavi", "degerlendirildi": "yesil",
    "iyi": "yesil", "takip_gerekli": "sari", "endise": "kirmizi",
    "odendi": "yesil",
    "onay_bekliyor": "sari", "yayinda": "yesil", "kavustu": "mavi", "arsiv": "gri",
    "kayip": "kirmizi", "bulundu": "mavi",
    "acik": "kirmizi", "kapandi": "gri",
    "yuksek": "kirmizi", "orta": "sari", "dusuk": "gri",
    "aktif": "yesil",
    "ekleme": "yesil", "guncelleme": "mavi", "silme": "kirmizi", "onay": "mor", "diger": "gri",
}

# Yaş grupları (ay cinsinden alt-üst sınır)
YAS_GRUPLARI = {
    "yavru": ("Yavru (0-1 yaş)", 0, 11),
    "genc": ("Genç (1-3 yaş)", 12, 35),
    "yetiskin": ("Yetişkin (3-8 yaş)", 36, 95),
    "yasli": ("Yaşlı (8+ yaş)", 96, 600),
}

ILLER = [
    "Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Aksaray", "Amasya", "Ankara", "Antalya", "Ardahan",
    "Artvin", "Aydın", "Balıkesir", "Bartın", "Batman", "Bayburt", "Bilecik", "Bingöl", "Bitlis", "Bolu",
    "Burdur", "Bursa", "Çanakkale", "Çankırı", "Çorum", "Denizli", "Diyarbakır", "Düzce", "Edirne",
    "Elazığ", "Erzincan", "Erzurum", "Eskişehir", "Gaziantep", "Giresun", "Gümüşhane", "Hakkari", "Hatay",
    "Iğdır", "Isparta", "İstanbul", "İzmir", "Kahramanmaraş", "Karabük", "Karaman", "Kars", "Kastamonu",
    "Kayseri", "Kırıkkale", "Kırklareli", "Kırşehir", "Kilis", "Kocaeli", "Konya", "Kütahya", "Malatya",
    "Manisa", "Mardin", "Mersin", "Muğla", "Muş", "Nevşehir", "Niğde", "Ordu", "Osmaniye", "Rize",
    "Sakarya", "Samsun", "Siirt", "Sinop", "Sivas", "Şanlıurfa", "Şırnak", "Tekirdağ", "Tokat", "Trabzon",
    "Tunceli", "Uşak", "Van", "Yalova", "Yozgat", "Zonguldak",
]


def secenekler(grup):
    """Form <select> listeleri için [(kod, etiket), ...] döndürür."""
    return list(ETIKETLER[grup].items())
