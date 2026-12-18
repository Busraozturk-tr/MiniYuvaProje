"""
HAYVAN BAKIMI SAYFALARININ YAZILARI (Kedi bakımı, Köpek bakımı, Kuş bakımı...)
======================================================================
Bu dosyada sadece YAZI / İÇERİK var, kod yok. Örneğin kedi bakımı sayfasındaki bir cümleyi değiştirmek için
aşağıdaki KEDI = { ... } bölümünde o cümleyi bulup değiştirmeniz yeterli.
Sayfanın görünümü: templates/bakim/tur_sayfasi.html  ·  Sayfayı açan kod: bakim.py > tur()
Irkların (Tekir, Golden...) yazıları veritabanındadır; admin panelinden düzenlenir.
"""

# ----------------------------------------------------------------------
# TÜR SAYFALARININ YAZILARI (Kedi bakımı, Köpek bakımı...)
# Örnek: kedi bakımı sayfasındaki bir yazıyı değiştirmek için aşağıdaki KEDI sözlüğünü düzenleyin.
# Irkların (Tekir, Golden...) yazıları veritabanındadır; admin panelinden düzenlenir.
# ----------------------------------------------------------------------

# --- KEDİ BAKIMI (/bakim/tur/kedi) ---
KEDI = {
    # Menüdeki adı
    "ad": "Kedi",
    # Sayfa başlığı
    "baslik": "Kedi bakımı",
    # Başlığın altındaki kısa açıklama
    "aciklama": "Doğru beslenme, düzenli veteriner kontrolü ve güvenli bir yaşam alanı.",
    # Üstteki fotoğraflı alanın vurgulu cümlesi
    "kapak_baslik": "Bir kedinin ihtiyacı yalnızca sevgi değildir.",
    # Üstteki fotoğraflı alanın metni
    "kapak_metin": "Kediler kendine özgü davranışları, beslenme ve sağlık ihtiyaçları olan canlılardır. Günlük ihtiyaçlarını tanımak, davranış değişikliklerini erken fark etmenizi sağlar.",
    # 01. Genel bakım kartları: (etiket, başlık, metin)
    "temeller": [
        ("Beslenme", "Yaşına uygun mama", "Yavru, yetişkin ve yaşlı kedilerin ihtiyaçları farklıdır. Mama değişimi birkaç güne yayılarak yapılmalıdır."),
        ("Su", "Temiz ve taze su", "Su kabı her gün yıkanmalı, mama kabından ayrı bir yere konmalıdır. Su tüketimindeki belirgin değişim veterinere danışılmalıdır."),
        ("Tuvalet", "Kum kabı hijyeni", "Topaklar her gün temizlenmeli. Genel öneri: kedi sayısı kadar kum kabı + bir fazlası."),
        ("Tüy ve tırnak", "Düzenli bakım", "Kısa tüylüler haftada birkaç kez, uzun tüylüler daha sık taranmalı. Tırnak kesiminde canlı dokuya yaklaşılmamalıdır."),
        ("Hareket", "Oyun ve egzersiz", "Olta oyuncakları ve tırmanma alanları; gün içinde kısa oyun seansları hem bedeni hem zihni çalıştırır."),
        ("Güvenlik", "Güvenli yaşam alanı", "Pencere ve balkonlar korunmalı; ip, küçük nesneler, ilaç ve temizlik ürünleri ulaşılamaz yerde olmalıdır."),
    ],
    # 02. Beslenme: dikkat edilecekler
    "beslenme": [
        "Kediler zorunlu etoburdur; hayvansal protein içeren tam ve dengeli mama kullanılmalıdır.",
        "Günlük miktar, ambalajdaki öneri ve kedinin vücut kondisyonuna göre ayarlanmalıdır.",
        "Ödül mamaları günlük beslenmenin küçük bir bölümünü oluşturmalıdır.",
        "Yeni mamaya geçiş 7-10 güne yayılarak kademeli yapılmalıdır.",
        "Ev yapımı beslenme, veteriner hekimle birlikte planlanmalıdır.",
    ],
    # 02. Beslenme: verilmemesi gerekenler
    "zararli": [
        "Soğan ve sarımsak",
        "Çikolata, kahve ve kafein",
        "Alkol",
        "Üzüm ve kuru üzüm",
        "Çiğ hamur ve bozulmuş yiyecekler",
        "Pişmiş kemik",
        "Veteriner önerisi olmadan insan ilaçları",
    ],
    # 03. Belirtiler tablosu: (belirti, olası neden, ne yapmalı)
    "belirtiler": [
        ("İştahsızlık", "Hastalık, ağrı veya stres", "Veterinerle görüşün"),
        ("Sık kusma", "Sindirim veya başka bir sağlık sorunu", "Tekrarlıyorsa muayene"),
        ("Tuvalete çıkamama", "İdrar yolu tıkanıklığı olabilir", "Beklemeden acil veteriner"),
        ("Halsizlik ve saklanma", "Ağrı, hastalık veya yoğun stres", "Davranış değişikliğini değerlendirin"),
        ("Hızlı veya zor nefes alma", "Solunum veya dolaşım sorunu", "Acil veteriner desteği"),
    ],
    # Belirtilerin altındaki uyarı kutusu: (başlık, metin)
    "acil": ("Acil durum: İdrar yapamama", "Özellikle erkek kedilerde idrar kanalının tıkanması hayati tehlike oluşturur. Kediniz kum kabına sık gidiyor, ıkınıyor ama idrar çıkaramıyorsa vakit kaybetmeden veterinere gidin."),
    # Sayfadaki cümlelerde kullanılan adlar
    "tekil": "kedi",
    "cogul": "kediler",
    # Sahiplendirme listesinde hangi tür açılsın
    "hayvan_tur": "kedi",
    "grup": "Irk",
    "irklar_basligi": "Irklara göre kedi bakımı",
    "farklar_basligi": "Irkların farkları",
    "irklar_kelimesi": "kedi ırkları",
    "tuy_etiketi": "Tüy",
    "agirlik_etiketi": "Ağırlık",
    "bakim_etiketi": "Tüy bakımı",
    "farklar_aciklama": "Aynı türden olsalar da tüy bakımı, enerji ve sağlık riskleri ırka göre değişir.",
}

# --- KÖPEK BAKIMI (/bakim/tur/kopek) ---
KOPEK = {
    # Menüdeki adı
    "ad": "Köpek",
    # Sayfa başlığı
    "baslik": "Köpek bakımı",
    # Başlığın altındaki kısa açıklama
    "aciklama": "Doğru beslenme, düzenli egzersiz, veteriner kontrolleri ve güvenli bir bağ.",
    # Üstteki fotoğraflı alanın vurgulu cümlesi
    "kapak_baslik": "İyi bir dostluk, doğru bakımla güçlenir.",
    # Üstteki fotoğraflı alanın metni
    "kapak_metin": "Köpekler beslenmenin yanında hareket etmeye, öğrenmeye ve sosyalleşmeye ihtiyaç duyar. İhtiyaçları yaşına, boyutuna, ırkına ve sağlığına göre değişir.",
    # 01. Genel bakım kartları: (etiket, başlık, metin)
    "temeller": [
        ("Beslenme", "Yaşa ve boyuta uygun mama", "Küçük, orta ve büyük ırkların enerji ihtiyacı farklıdır; yaşam evresine uygun mama seçilmelidir."),
        ("Su", "Temiz içme suyu", "Özellikle sıcak havada ve egzersiz sonrası su ihtiyacı artar; kap her zaman dolu olmalıdır."),
        ("Egzersiz", "Günlük hareket", "Yürüyüş ve kontrollü oyun; süre ırka, yaşa ve sağlık durumuna göre ayarlanmalıdır."),
        ("Hijyen", "Tüy ve deri bakımı", "Tüyler düzenli taranmalı; deri kızarıklık, yara ve parazit açısından kontrol edilmelidir."),
        ("Pati", "Pati ve tırnak", "Yürüyüş sonrası patilerde kesik ve yabancı cisim kontrol edilmeli, tırnaklar kısaltılmalıdır."),
        ("Diş", "Ağız ve diş bakımı", "Köpeklere özel diş fırçası ve macunuyla bakım yapılmalı; insan diş macunu kullanılmamalıdır."),
    ],
    # 02. Beslenme: dikkat edilecekler
    "beslenme": [
        "Yavrular için büyüme dönemine uygun, büyük ırk yavrular için büyük ırka özel mama tercih edilmelidir.",
        "Yetişkinlerde porsiyon, kilo ve aktivite düzeyine göre ayarlanmalıdır.",
        "Yaşlı köpeklerde kilo, hareket ve sağlık sorunları dikkate alınmalıdır.",
        "Mama değişimi 7-10 güne yayılarak yapılmalıdır.",
        "Ödüller günlük kalori ihtiyacının küçük bir bölümünü oluşturmalıdır.",
    ],
    # 02. Beslenme: verilmemesi gerekenler
    "zararli": [
        "Çikolata ve kakao",
        "Üzüm ve kuru üzüm",
        "Soğan ve sarımsak",
        "Ksilitol içeren şekersiz ürünler",
        "Alkol ve kafein",
        "Çiğ mayalı hamur",
        "Pişmiş kemik",
        "Veteriner önerisi olmadan insan ilaçları",
    ],
    # 03. Belirtiler tablosu: (belirti, olası neden, ne yapmalı)
    "belirtiler": [
        ("İştahsızlık", "Ağrı, sindirim sorunu veya hastalık", "Devam ediyorsa muayene"),
        ("Şiddetli kaşıntı", "Parazit, alerji veya deri hastalığı", "Deri ve parazit kontrolü"),
        ("Topallama", "Yaralanma, eklem veya kas sorunu", "Egzersizi durdurup veterinere danışın"),
        ("Tekrarlayan kusma", "Sindirim sistemi sorunu", "Veteriner değerlendirmesi"),
        ("Karında şişlik ve sonuçsuz öğürme", "Mide genişlemesi-dönmesi olabilir", "Beklemeden acil veteriner"),
    ],
    # Belirtilerin altındaki uyarı kutusu: (başlık, metin)
    "acil": ("Acil durum: Karında şişlik ve sonuçsuz öğürme", "Özellikle büyük ve derin göğüslü köpeklerde karında ani şişlik, huzursuzluk ve kusmaya çalışıp kusamama mide dönmesi belirtisi olabilir. Derhal acil veterinere gidin."),
    # Sayfadaki cümlelerde kullanılan adlar
    "tekil": "köpek",
    "cogul": "köpekler",
    # Sahiplendirme listesinde hangi tür açılsın
    "hayvan_tur": "kopek",
    "grup": "Irk",
    "irklar_basligi": "Irklara göre köpek bakımı",
    "farklar_basligi": "Irkların farkları",
    "irklar_kelimesi": "köpek ırkları",
    "tuy_etiketi": "Tüy",
    "agirlik_etiketi": "Ağırlık",
    "bakim_etiketi": "Tüy bakımı",
    "farklar_aciklama": "Aynı türden olsalar da tüy bakımı, enerji ve sağlık riskleri ırka göre değişir.",
}

# --- KUŞ BAKIMI (/bakim/tur/kus) ---
KUS = {
    # Menüdeki adı
    "ad": "Kuş",
    # Sayfa başlığı
    "baslik": "Kuş bakımı",
    # Başlığın altındaki kısa açıklama
    "aciklama": "Uygun beslenme, temiz bir yaşam alanı, günlük ilgi ve düzenli veteriner kontrolü.",
    # Üstteki fotoğraflı alanın vurgulu cümlesi
    "kapak_baslik": "Küçük kanatlar, büyük mutluluklar.",
    # Üstteki fotoğraflı alanın metni
    "kapak_metin": "Kuşlar yem ve suyun yanında güvenli uçuş alanına, zihinsel aktiviteye ve sosyal etkileşime ihtiyaç duyar. Her türün bakım gereksinimleri farklıdır.",
    # 01. Genel bakım kartları: (etiket, başlık, metin)
    "temeller": [
        ("Beslenme", "Dengeli beslenme", "Yalnızca tohumla beslenmek bazı kuşlarda besin eksikliğine yol açabilir; türe uygun yem seçilmelidir."),
        ("Su", "Temiz ve taze su", "Su her gün yenilenmeli, suluk düzenli temizlenmelidir."),
        ("Kafes", "Uygun yaşam alanı", "Kuşun kanatlarını rahatça açabileceği büyüklükte bir kafes seçilmelidir."),
        ("Hijyen", "Kafes temizliği", "Yemlik ve suluklar yıkanmalı, kirli altlıklar bekletilmeden değiştirilmelidir."),
        ("Aktivite", "Uçuş ve oyun", "Güvenli bir odada uçma fırsatı ve türüne uygun oyuncaklar sunulmalıdır."),
        ("Dinlenme", "Kaliteli uyku", "Gece boyunca sakin, karanlık ve güvenli bir ortam sağlanmalıdır."),
    ],
    # 02. Beslenme: dikkat edilecekler
    "beslenme": [
        "Muhabbet kuşu ve kanarya için türe uygun kaliteli yem karışımı tercih edilmelidir.",
        "Papağanlarda uygun pelet yem, sebze ve kontrollü miktarda meyve beslenmenin parçası olabilir.",
        "Yeşil yapraklı sebzeler küçük porsiyonlarla sunulabilir; taze yiyecekler kafeste bekletilmemelidir.",
        "Yeni besinler küçük miktarlarla ve kontrollü tanıtılmalıdır.",
    ],
    # 02. Beslenme: verilmemesi gerekenler
    "zararli": [
        "Avokado",
        "Çikolata ve kakao",
        "Kahve, çay ve enerji içecekleri",
        "Alkol",
        "Soğan ve sarımsak",
        "Tuzlu, şekerli ve yağlı yiyecekler",
        "Küflenmiş besinler",
        "Bazı meyvelerin çekirdekleri",
    ],
    # 03. Belirtiler tablosu: (belirti, olası neden, ne yapmalı)
    "belirtiler": [
        ("İştahsızlık", "Sindirim veya başka bir sağlık sorunu", "Veteriner değerlendirmesi"),
        ("Sürekli kabarık durma", "Üşüme, stres veya hastalık", "Gecikmeden veteriner"),
        ("Nefes alırken kuyruk hareketi", "Solunum güçlüğü", "Acil veteriner"),
        ("Dışkıda belirgin değişiklik", "Beslenme veya sindirim sorunu", "Veteriner değerlendirmesi"),
        ("Kafes tabanında durma", "Güçsüzlük veya ciddi hastalık", "Acil veteriner"),
    ],
    # Belirtilerin altındaki uyarı kutusu: (başlık, metin)
    "acil": ("Kuşlarda belirtileri bekletmeyin", "Kuşlar hastalığı uzun süre gizleyebilir. Yem yemiyor, kafes tabanında duruyor ya da nefes almakta zorlanıyorsa vakit kaybetmeden kuşlar konusunda deneyimli bir veterinere başvurun."),
    # Sayfadaki cümlelerde kullanılan adlar
    "tekil": "kuş",
    "cogul": "kuşlar",
    # Sahiplendirme listesinde hangi tür açılsın
    "hayvan_tur": "kus",
    "grup": "Irk",
    "irklar_basligi": "Irklara göre kuş bakımı",
    "farklar_basligi": "Irkların farkları",
    "irklar_kelimesi": "kuş ırkları",
    "tuy_etiketi": "Tüy",
    "agirlik_etiketi": "Ağırlık",
    "bakim_etiketi": "Tüy bakımı",
    "farklar_aciklama": "Aynı türden olsalar da tüy bakımı, enerji ve sağlık riskleri ırka göre değişir.",
}

# --- TAVŞAN BAKIMI (/bakim/tur/tavsan) ---
TAVSAN = {
    # Menüdeki adı
    "ad": "Tavşan",
    # Sayfa başlığı
    "baslik": "Tavşan bakımı",
    # Başlığın altındaki kısa açıklama
    "aciklama": "Sınırsız kuru ot, geniş yaşam alanı ve sakin bir ortam.",
    # Üstteki fotoğraflı alanın vurgulu cümlesi
    "kapak_baslik": "Tavşanlar kafesten fazlasını hak eder.",
    # Üstteki fotoğraflı alanın metni
    "kapak_metin": "8-12 yıl yaşayabilen tavşanlar sosyal, meraklı ve hassas hayvanlardır. Doğru beslenme ve yeterli hareket alanı sağlıklarının temelidir.",
    # 01. Genel bakım kartları: (etiket, başlık, metin)
    "temeller": [
        ("Beslenme", "Sınırsız kuru ot", "Beslenmenin temeli her zaman ulaşılabilir kaliteli kuru ottur; dişlerin aşınmasını da sağlar."),
        ("Yeşillik", "Günlük taze yeşillik", "Tavşana uygun yapraklı yeşillikler her gün, yeni olanlar azar azar verilmelidir."),
        ("Alan", "Geniş yaşam alanı", "Küçük bir kafes yetmez; her gün zıplayıp koşabileceği güvenli bir alan gerekir."),
        ("Tuvalet", "Tuvalet alışkanlığı", "Tavşanlar kum kabı kullanmayı öğrenebilir; tavşana uygun kâğıt bazlı altlık kullanılmalıdır."),
        ("Tüy", "Tüy bakımı", "Tüy değişiminde daha sık taranmalıdır; tavşanlar yuttukları tüyü kusamaz."),
        ("Güvenlik", "Kablo ve ev güvenliği", "Kemirme içgüdüsü güçlüdür; kablolar ve zehirli bitkiler ulaşılamaz olmalıdır."),
    ],
    # 02. Beslenme: dikkat edilecekler
    "beslenme": [
        "Günlük beslenmenin büyük kısmını kuru ot oluşturmalıdır.",
        "Pellet yem sınırlı miktarda verilmelidir.",
        "Havuç ve meyveler şekerli olduğu için yalnızca küçük ödüller olarak verilmelidir.",
        "Taze ve temiz su her zaman ulaşılabilir olmalıdır.",
    ],
    # 02. Beslenme: verilmemesi gerekenler
    "zararli": [
        "Çikolata",
        "Avokado",
        "Soğan ve sarımsak",
        "Ekmek, kraker ve tahıllı atıştırmalıklar",
        "Buzdağı marulu (bol miktarda)",
        "Ev bitkilerinin çoğu",
    ],
    # 03. Belirtiler tablosu: (belirti, olası neden, ne yapmalı)
    "belirtiler": [
        ("12 saatten uzun yememe", "Sindirim sisteminin durması (staz) olabilir", "Acil veteriner"),
        ("Dışkının azalması/kesilmesi", "Sindirim sorunu", "Beklemeden veteriner"),
        ("Salya ve iştah azalması", "Diş sorunu", "Diş kontrolü"),
        ("Başın yana eğilmesi", "Kulak veya nörolojik sorun", "Veteriner muayenesi"),
        ("Kambur oturma ve hareketsizlik", "Ağrı belirtisi olabilir", "Veteriner değerlendirmesi"),
    ],
    # Belirtilerin altındaki uyarı kutusu: (başlık, metin)
    "acil": ("Tavşanlarda iştahsızlık acil durumdur", "Tavşanın sindirim sistemi sürekli çalışmalıdır. Yemeyi bırakan ya da dışkısı kesilen bir tavşanı ertesi güne bırakmadan veterinere götürün."),
    # Sayfadaki cümlelerde kullanılan adlar
    "tekil": "tavşan",
    "cogul": "tavşanlar",
    # Sahiplendirme listesinde hangi tür açılsın
    "hayvan_tur": "tavsan",
    "grup": "Irk",
    "irklar_basligi": "Irklara göre tavşan bakımı",
    "farklar_basligi": "Irkların farkları",
    "irklar_kelimesi": "tavşan ırkları",
    "tuy_etiketi": "Tüy",
    "agirlik_etiketi": "Ağırlık",
    "bakim_etiketi": "Tüy bakımı",
    "farklar_aciklama": "Aynı türden olsalar da tüy bakımı, enerji ve sağlık riskleri ırka göre değişir.",
}

# --- KEMİRGEN BAKIMI (/bakim/tur/kemirgen) ---
KEMIRGEN = {
    # Menüdeki adı
    "ad": "Kemirgenler",
    # Sayfa başlığı
    "baslik": "Kemirgen bakımı",
    # Başlığın altındaki kısa açıklama
    "aciklama": "Hamster, ginepig ve şinşilla: geniş alan, doğru beslenme ve sürekli uzayan dişler.",
    # Üstteki fotoğraflı alanın vurgulu cümlesi
    "kapak_baslik": "Küçük beden, büyük sorumluluk.",
    # Üstteki fotoğraflı alanın metni
    "kapak_metin": "Kemirgenler çoğu zaman \"kolay bakılır\" diye sahiplenilir. Oysa her türün yaşam alanı, sosyal ihtiyacı ve beslenmesi farklıdır; küçük kafesler ve yanlış yemler ömürlerini kısaltır.",
    # 01. Genel bakım kartları: (etiket, başlık, metin)
    "temeller": [
        ("Araştırma", "Türü tanıyarak sahiplenin", "Hamster gece aktiftir ve yalnız yaşar; ginepig ve şinşilla ise arkadaş ister. Sahiplenmeden önce türün ihtiyaçlarını öğrenin."),
        ("Yaşam alanı", "Geniş taban alanı", "Mağazalardaki küçük kafesler yetersizdir. Koşabileceği, kazabileceği ve saklanabileceği geniş bir alan gerekir."),
        ("Dişler", "Sürekli uzayan dişler", "Kemirgenlerin ön dişleri ömür boyu uzar. Kuru ot ve güvenli kemirme dalları dişlerin aşınmasını sağlar."),
        ("Altlık", "Tozsuz, kokusuz altlık", "Kağıt bazlı ya da tozsuz talaş kullanın. Çam ve sedir talaşı ile parfümlü altlıklar solunum yolunu tahriş eder."),
        ("Sıcaklık", "Serin ve sakin oda", "Doğrudan güneş, kalorifer yanı ve cereyan uygun değildir. Şinşillalar 24 °C üzerindeki sıcaklıkta hayati risk yaşar."),
        ("Veteriner", "Egzotik hayvan veterineri", "Kemirgenler hastalığı uzun süre gizler. Egzotik hayvanlara bakan bir veteriner hekimi önceden belirleyin."),
    ],
    # 02. Beslenme: dikkat edilecekler
    "beslenme": [
        "Hamster: kaliteli hamster yemi, az miktarda taze sebze ve ara sıra protein (haşlanmış yumurta gibi).",
        "Ginepig: sınırsız kuru ot, her gün taze sebze ve C vitamini kaynağı (kırmızı biber gibi).",
        "Şinşilla: sınırsız kuru ot ve şinşilla peleti; taze sebze ve meyve çok az ya da hiç verilmez.",
        "Yeni yiyecekler azar azar tanıtılmalı, dışkı takip edilmelidir.",
        "Su her gün yenilenmeli, su şişesinin akıp akmadığı kontrol edilmelidir.",
    ],
    # 02. Beslenme: verilmemesi gerekenler
    "zararli": [
        "Çikolata, şekerli ve tuzlu yiyecekler",
        "Soğan, sarımsak ve pırasa",
        "Avokado",
        "Turunçgiller (hamster)",
        "Çiğ fasulye, patates ve filizleri",
        "Fındık-fıstık ve kuruyemiş (şinşilla, ginepig)",
        "İnsan yemekleri ve baharatlı gıdalar",
    ],
    # 03. Belirtiler tablosu: (belirti, olası neden, ne yapmalı)
    "belirtiler": [
        ("Islak kuyruk / ishal", "Hamsterda ciddi enfeksiyon", "Aynı gün veteriner"),
        ("Yiyememe, salya akması", "Diş uzaması", "Veteriner değerlendirmesi"),
        ("Dışkı yapmama, şişkin karın", "Sindirim durması", "Acil veteriner"),
        ("Burun-göz akıntısı, hırıltı", "Solunum yolu enfeksiyonu", "Veteriner değerlendirmesi"),
        ("Tüy dökülmesi, kaşıntı", "Parazit, mantar veya stres", "Veteriner değerlendirmesi"),
        ("Kambur oturma, hareketsizlik", "Ağrı veya ciddi hastalık", "Gecikmeden veteriner"),
    ],
    # Belirtilerin altındaki uyarı kutusu: (başlık, metin)
    "acil": ("Kemirgenler çok hızlı kötüleşir", "12 saati aşan yememe, dışkı yapmama, nefes darlığı ya da sırt üstü hareketsizlik acil durumdur. Bekletmeden egzotik hayvanlara bakan bir veterinere başvurun."),
    # Sayfadaki cümlelerde kullanılan adlar
    "tekil": "kemirgen",
    "cogul": "kemirgenler",
    # Sahiplendirme listesinde hangi tür açılsın
    "hayvan_tur": "diger",
    "grup": "Tür",
    "irklar_basligi": "Türlere göre kemirgen bakımı",
    "farklar_basligi": "Türlerin farkları",
    "irklar_kelimesi": "kemirgen türleri",
    "bakim_etiketi": "Düzenli bakım",
    "farklar_aciklama": "Hepsi kemirgen ama ihtiyaçları farklı: kimi yalnız yaşamalı, kimi arkadaşsız mutsuz olur; kimi sıcağa çok hassastır.",
    "tuy_etiketi": "Tüy",
    "agirlik_etiketi": "Ağırlık",
}

# --- SÜRÜNGEN BAKIMI (/bakim/tur/surungen) ---
SURUNGEN = {
    # Menüdeki adı
    "ad": "Sürüngenler",
    # Sayfa başlığı
    "baslik": "Sürüngen bakımı",
    # Başlığın altındaki kısa açıklama
    "aciklama": "Geko, sakallı ejder ve yılanlar: doğru sıcaklık, ışık ve beslenme düzeni.",
    # Üstteki fotoğraflı alanın vurgulu cümlesi
    "kapak_baslik": "Isıyı ve ışığı siz sağlarsınız.",
    # Üstteki fotoğraflı alanın metni
    "kapak_metin": "Sürüngenler vücut ısısını kendileri üretemez; sıcaklığı ortamdan alır. Bu yüzden terrarium, ısı kaynağı ve ışık düzeni doğru kurulmadan sağlıklı yaşayamazlar.",
    # 01. Genel bakım kartları: (etiket, başlık, metin)
    "temeller": [
        ("Terrarium", "Türe uygun alan", "Yatay, iyi havalanan ve kilitli kapaklı bir terrarium gerekir. Boyutu hayvanın yetişkin haline göre seçilmelidir."),
        ("Sıcaklık", "Sıcak ve serin bölge", "Terrariumun bir ucu sıcak, diğer ucu serin olmalı; hayvan ihtiyacına göre yer değiştirir. İki ayrı termometre kullanın."),
        ("Işık", "UVB ve gün düzeni", "Sakallı ejder gibi gündüz türler UVB lamba olmadan kemik hastalığına yakalanır. Işık günde 12-14 saat açık kalmalıdır."),
        ("Nem", "Doğru nem oranı", "Çok kuru ortam deri değiştirmeyi zorlaştırır, çok nemli ortam enfeksiyona yol açar. Higrometre ile takip edin."),
        ("Beslenme", "Canlı besin ve takviye", "Böcekler türe uygun boyutta olmalı; kalsiyum ve vitamin tozuyla takviye edilmelidir."),
        ("Hijyen", "Temizlik ve el yıkama", "Dışkılar her gün alınmalı. Sürüngenler Salmonella taşıyabilir; dokunduktan sonra eller yıkanmalıdır."),
    ],
    # 02. Beslenme: dikkat edilecekler
    "beslenme": [
        "Leopar geko: canlı böcekler (çekirge, un kurdu, dubia hamamböceği); bitkisel besin yemez.",
        "Yılanlar: dondurulmuş ve tamamen çözdürülmüş fare; canlı av yılanı yaralayabilir.",
        "Sakallı ejder: yavruyken çoğunlukla böcek, yetişkinde çoğunlukla yeşillik ve sebze.",
        "Böcekler kalsiyum tozuna bulanarak verilir; haftada bir multivitamin eklenir.",
        "Böcek, hayvanın iki gözü arasındaki mesafeden büyük olmamalıdır.",
        "Sığ bir su kabı her zaman bulunmalı ve temiz tutulmalıdır.",
    ],
    # 02. Beslenme: verilmemesi gerekenler
    "zararli": [
        "Ateş böcekleri (zehirlidir)",
        "Doğadan toplanmış böcekler (ilaç ve parazit riski)",
        "Avokado ve ıspanak (sakallı ejder)",
        "Marul (besin değeri düşük, ishal yapar)",
        "Meyveyi fazla vermek",
        "Kum altlık (yutulursa tıkanma yapar)",
    ],
    # 03. Belirtiler tablosu: (belirti, olası neden, ne yapmalı)
    "belirtiler": [
        ("Bacaklarda titreme, yumuşak çene", "Kalsiyum/UVB eksikliği (MBD)", "Acil veteriner, ışık düzenini kontrol et"),
        ("Parmak ucunda eski deri kalması", "Düşük nem", "Nemli saklanma kutusu, gerekirse veteriner"),
        ("İnce kuyruk, kilo kaybı", "Parazit veya beslenme sorunu", "Veteriner değerlendirmesi"),
        ("Ağzı açık nefes, balon şişirme", "Solunum enfeksiyonu", "Veteriner değerlendirmesi"),
        ("Günlerce dışkı yapmama", "Tıkanma veya düşük sıcaklık", "Sıcaklığı kontrol et, veteriner"),
        ("Kuyruk kopması (geko)", "Stres veya yanlış tutma", "Temiz tut, enfeksiyona karşı izle"),
    ],
    # Belirtilerin altındaki uyarı kutusu: (başlık, metin)
    "acil": ("Sürüngenlerde hastalık geç fark edilir", "Hareketsizlik, yememe, titreme ya da ağzı açık nefes alma görülürse önce sıcaklığı kontrol edin ve bekletmeden sürüngenlere bakan bir veterinere başvurun."),
    # Sayfadaki cümlelerde kullanılan adlar
    "tekil": "sürüngen",
    "cogul": "sürüngenler",
    # Sahiplendirme listesinde hangi tür açılsın
    "hayvan_tur": "diger",
    "grup": "Tür",
    "irklar_basligi": "Türlere göre sürüngen bakımı",
    "farklar_basligi": "Türlerin farkları",
    "irklar_kelimesi": "sürüngen türleri",
    "tuy_etiketi": "Görünüm",
    "agirlik_etiketi": "Boyut",
    "bakim_etiketi": "Düzenli bakım",
    "farklar_aciklama": "Kimi gece, kimi gündüz aktiftir; kimi böcek, kimi fare ya da yeşillik yer. Işık ve sıcaklık ihtiyaçları buna göre değişir.",
}

# --- AKVARYUM BALIĞI BAKIMI (/bakim/tur/balik) ---
BALIK = {
    # Menüdeki adı
    "ad": "Balıklar",
    # Sayfa başlığı
    "baslik": "Akvaryum balığı bakımı",
    # Başlığın altındaki kısa açıklama
    "aciklama": "Japon balığı, beta, lepistes ve diğerleri: doğru akvaryum ve temiz su.",
    # Üstteki fotoğraflı alanın vurgulu cümlesi
    "kapak_baslik": "Balığın sağlığı, suyun sağlığıdır.",
    # Üstteki fotoğraflı alanın metni
    "kapak_metin": "Akvaryum balıkları hastalıkların çoğunu kirli ve dengesiz sudan kapar. Doğru boyutta, filtreli ve önceden olgunlaştırılmış bir akvaryum, balık seçiminden daha önemlidir.",
    # 01. Genel bakım kartları: (etiket, başlık, metin)
    "temeller": [
        ("Akvaryum", "Fanus değil, akvaryum", "Fanuslarda filtre yoktur ve su hızla kirlenir. Türüne uygun litrajda, filtreli bir akvaryum gerekir."),
        ("Olgunlaştırma", "Balık eklemeden önce", "Yeni akvaryum 3-6 hafta balıksız çalıştırılmalı; faydalı bakteriler oluşmadan konan balıklar zehirlenir."),
        ("Su değişimi", "Haftalık kısmi değişim", "Her hafta suyun yaklaşık %25'i, klor giderici eklenmiş ve aynı sıcaklıktaki suyla değiştirilmelidir."),
        ("Sıcaklık", "Isıtıcı ve termometre", "Tropikal balıklar 24-28 °C ister. Japon balığı ise oda sıcaklığında yaşar; türleri karıştırmayın."),
        ("Uyumlu türler", "Doğru balık bir arada", "Saldırgan türler, yüzgeç ısıranlar ve çok farklı sıcaklık isteyenler aynı akvaryuma konmaz."),
        ("Beslenme", "Az ve düzenli", "Günde 1-2 kez, 2-3 dakikada bitecek kadar yem verin. Artan yem suyu bozar."),
    ],
    # 02. Beslenme: dikkat edilecekler
    "beslenme": [
        "Türüne uygun yem: Japon balığı yemi, tropikal pul yem, beta peleti.",
        "Haftada birkaç kez dondurulmuş ya da canlı yem (artemia, kan kurdu) renkleri canlandırır.",
        "Japon balıklarına kabuğu soyulmuş haşlanmış bezelye sindirim için iyi gelir.",
        "Tatile çıkarken uzun süreli yem blokları yerine otomatik yemlik tercih edin.",
        "Haftada bir gün yem vermemek sindirimi rahatlatır.",
    ],
    # 02. Beslenme: verilmemesi gerekenler
    "zararli": [
        "Ekmek, bisküvi ve insan yiyecekleri",
        "Fazla yem (suyu bozar)",
        "Klorlu, dinlendirilmemiş çeşme suyu",
        "Sabun ve deterjan (akvaryum malzemelerinde)",
        "Ani sıcaklık değişimleri",
        "Akvaryuma doğadan su ve bitki koymak",
    ],
    # 03. Belirtiler tablosu: (belirti, olası neden, ne yapmalı)
    "belirtiler": [
        ("Yüzgeçlerde beyaz noktalar", "Beyaz nokta (ich) hastalığı", "Su kalitesini kontrol et, tedavi için danış"),
        ("Su yüzeyinde hava yutma", "Oksijen azlığı veya kirli su", "Kısmi su değişimi, filtreyi kontrol et"),
        ("Yüzgeçlerde yırtılma, erime", "Yüzgeç çürümesi", "Su değişimi, gerekirse tedavi"),
        ("Dengesiz, yan yüzme", "Yüzme kesesi sorunu", "1-2 gün aç bırak, sonra bezelye"),
        ("Şişkin karın, kalkık pullar", "Ciddi iç enfeksiyon", "Balığı ayır, uzmana danış"),
        ("Dipte hareketsiz durma", "Soğuk su veya hastalık", "Sıcaklığı ve su değerlerini ölç"),
    ],
    # Belirtilerin altındaki uyarı kutusu: (başlık, metin)
    "acil": ("Birden fazla balık hastaysa sorun sudadır", "Aynı anda birkaç balıkta hastalık ya da ölüm görülürse hemen kısmi su değişimi yapın, filtreyi ve sıcaklığı kontrol edin; su testi ile amonyak ve nitrit değerlerini ölçün."),
    # Sayfadaki cümlelerde kullanılan adlar
    "tekil": "balık",
    "cogul": "balıklar",
    # Sahiplendirme listesinde hangi tür açılsın
    "hayvan_tur": "diger",
    "grup": "Tür",
    "irklar_basligi": "Türlere göre balık bakımı",
    "farklar_basligi": "Türlerin farkları",
    "irklar_kelimesi": "balık türleri",
    "tuy_etiketi": "Görünüm",
    "agirlik_etiketi": "Boyut",
    "bakim_etiketi": "Su bakımı",
    "farklar_aciklama": "Kimi soğuk, kimi ılık su ister; kimi sürü halinde yaşamalı, kimi yalnız kalmalıdır.",
}

# --- KAPLUMBAĞA BAKIMI (/bakim/tur/kaplumbaga) ---
KAPLUMBAGA = {
    # Menüdeki adı
    "ad": "Kaplumbağalar",
    # Sayfa başlığı
    "baslik": "Kaplumbağa bakımı",
    # Başlığın altındaki kısa açıklama
    "aciklama": "Su ve kara kaplumbağaları: onlarca yıl süren bir sorumluluk.",
    # Üstteki fotoğraflı alanın vurgulu cümlesi
    "kapak_baslik": "Onlarca yıllık bir arkadaşlık.",
    # Üstteki fotoğraflı alanın metni
    "kapak_metin": "Kaplumbağalar küçükken avuç içine sığar ama büyür ve 20 yıldan uzun yaşar. UV ışık, doğru sıcaklık ve geniş bir alan olmadan kabuk ve kemik hastalıkları gelişir.",
    # 01. Genel bakım kartları: (etiket, başlık, metin)
    "temeller": [
        ("Alan", "Büyüdükçe büyüyen alan", "Plastik küçük kaplar uygun değildir. Su kaplumbağası geniş akvaryum, kara kaplumbağası geniş bir zemin alanı ister."),
        ("UVB ışık", "Kabuk ve kemik sağlığı", "UVB lamba olmadan kalsiyum kullanılamaz, kabuk yumuşar. Lamba 6-12 ayda bir yenilenmelidir."),
        ("Isı", "Isınma noktası", "Kaplumbağanın ısınabileceği bir lamba altı bölge ve daha serin bir bölge olmalıdır."),
        ("Su kaplumbağası", "Kuru alan ve güçlü filtre", "Tamamen sudan çıkıp kuruyabileceği bir platform şarttır. Filtre litrajın 2-3 katına göre seçilmelidir."),
        ("Kış uykusu", "Bilinçsizce yaptırılmaz", "Kara kaplumbağalarında kış uykusu ancak sağlıklı ve doğru hazırlanmış bireylerde, veteriner önerisiyle yapılmalıdır."),
        ("Hijyen", "Salmonella riski", "Kaplumbağalar Salmonella taşıyabilir. Dokunduktan sonra eller yıkanmalı, küçük çocuklar gözetimsiz bırakılmamalıdır."),
    ],
    # 02. Beslenme: dikkat edilecekler
    "beslenme": [
        "Su kaplumbağası: kaplumbağa yemi, yeşillikler ve ara sıra protein; yavrular her gün, yetişkinler gün aşırı.",
        "Kara kaplumbağası: ağırlıklı olarak yabani otlar (karahindiba, gelincik, yonca) ve yeşillikler.",
        "Kalsiyum takviyesi (sepya kemiği ya da kalsiyum tozu) sağlanmalıdır.",
        "Kuru karides tek başına yeterli bir besin değildir.",
        "Su kaplumbağaları suda yer; ayrı bir kapta beslemek akvaryumu temiz tutar.",
    ],
    # 02. Beslenme: verilmemesi gerekenler
    "zararli": [
        "Ekmek, süt ürünleri ve insan yiyecekleri",
        "Kedi-köpek maması (kara kaplumbağası)",
        "Meyveyi fazla vermek",
        "Marul (besin değeri düşük)",
        "Çiğ et ve işlenmiş et ürünleri",
        "Avokado",
    ],
    # 03. Belirtiler tablosu: (belirti, olası neden, ne yapmalı)
    "belirtiler": [
        ("Şiş ve kapalı gözler", "A vitamini eksikliği, enfeksiyon", "Veteriner değerlendirmesi"),
        ("Kabukta yumuşama", "Kalsiyum ve UVB eksikliği", "Lamba ve beslenmeyi gözden geçir, veteriner"),
        ("Kabukta beyaz, kokulu lekeler", "Kabuk enfeksiyonu (mantar/bakteri)", "Veteriner değerlendirmesi"),
        ("Burun akıntısı, ağızdan nefes", "Solunum enfeksiyonu", "Isıyı kontrol et, veteriner"),
        ("Yan yüzme, batamama", "Solunum veya sindirim sorunu", "Gecikmeden veteriner"),
        ("Uzun süre yememe", "Düşük sıcaklık veya hastalık", "Isı düzenini kontrol et, veteriner"),
    ],
    # Belirtilerin altındaki uyarı kutusu: (başlık, metin)
    "acil": ("Doğaya bırakmayın, doğadan almayın", "Su kaplumbağaları göllere bırakıldığında yerli türlere zarar verir. Kara kaplumbağaları ise koruma altındadır; doğadan toplanmamalıdır. Bakamayacak duruma gelirseniz bir hayvan koruma kuruluşuna başvurun."),
    # Sayfadaki cümlelerde kullanılan adlar
    "tekil": "kaplumbağa",
    "cogul": "kaplumbağalar",
    # Sahiplendirme listesinde hangi tür açılsın
    "hayvan_tur": "diger",
    "grup": "Tür",
    "irklar_basligi": "Türlere göre kaplumbağa bakımı",
    "farklar_basligi": "Türlerin farkları",
    "irklar_kelimesi": "kaplumbağa türleri",
    "tuy_etiketi": "Kabuk",
    "agirlik_etiketi": "Boyut",
    "bakim_etiketi": "Düzenli bakım",
    "farklar_aciklama": "Su kaplumbağası akvaryumda, kara kaplumbağası karada yaşar; alan, beslenme ve bakımları çok farklıdır.",
}

# Menüdeki sıra = buradaki sıra
TURLER = {
    "kedi": KEDI,
    "kopek": KOPEK,
    "kus": KUS,
    "tavsan": TAVSAN,
    "kemirgen": KEMIRGEN,
    "surungen": SURUNGEN,
    "balik": BALIK,
    "kaplumbaga": KAPLUMBAGA,
}

# Irkların farkları tablosundaki son iki sütun: ırk adresi -> (tüy/düzenli bakım, en çok dikkat)
IRK_FARKLARI = {
    # Kedi
    "tekir": ("Haftada 1-2 tarama", "Kısırlaştırma sonrası kilo kontrolü"),
    "van-kedisi": ("Haftada 2-3 tarama", "İşitme kontrolü, güneşe karşı beyaz deri"),
    "ankara-kedisi": ("Haftada 2 tarama", "Yalnız kalmaktan hoşlanmaz, çok oyun ister"),
    "british-shorthair": ("Haftada 2-3 tarama", "Kilo almaya çok yatkın; kalp taraması"),
    "british-longhair": ("Haftada 3-4 tarama", "Keçeleşme; koltuk altı ve karın kontrolü"),
    "scottish-fold": ("Haftada 1-4 (tüye göre)", "Eklem ağrısı; atlamayı kolaylaştıran düzen"),
    "iran-kedisi": ("Her gün tarama", "Göz ve yüz kıvrımı temizliği, solunum"),
    "siyam-kedisi": ("Haftada 1 tarama", "Yoğun ilgi ister, diş sağlığı"),
    # Köpek
    "melez-kopek": ("Tüy tipine göre", "İlk haftalarda sabır ve düzenli rutin"),
    "kangal": ("Haftada 1-2 tarama", "Geniş alan ve deneyimli eğitim"),
    "golden-retriever": ("Haftada 2-3 tarama", "Kalça displazisi, kulak kontrolü"),
    "labrador-retriever": ("Haftada 1-2 tarama", "Çok kolay kilo alır, porsiyon kontrolü"),
    "alman-coban-kopegi": ("Haftada 3-4 tarama", "Günlük zihinsel iş ve eğitim"),
    "beagle": ("Haftada 1 tarama", "Koku peşinde kaçma, mutlaka tasma"),
    "poodle": ("Sık tarama + 4-8 haftada tıraş", "Keçeleşme ve kulak içi tüyler"),
    "french-bulldog": ("Haftada 1 tarama", "Sıcakta nefes darlığı, yüz kıvrımları"),
    "chihuahua": ("Haftada 1-3 tarama", "Düşme/kırık riski, diş bakımı, soğuk"),
    "sibirya-kurdu": ("Tüy döneminde her gün", "Kaçma eğilimi, sıcağa hassasiyet"),
    # Kuş
    "muhabbet-kusu": ("Banyo kabı yeterli", "Yalnız kalırsa ilgi; tohum ağırlıklı beslenme"),
    "kanarya": ("Her gün banyo kabı", "Cereyan, duman ve gürültüden uzak durmalı"),
    "sultan-papagani": ("Su spreyi / banyo", "Gece korkusu, tüy tozu"),
    "jako-papagani": ("Su spreyi / banyo", "40-60 yıl ömür, tüy yolma, zihinsel uyarı"),
    "sevda-papagani": ("Banyo kabı", "Diğer kuşlara karşı kıskançlık, kemirme"),
    "iskender-papagani": ("Banyo kabı", "Sesli olabilir, güçlü gaga, geniş kafes"),
    # Tavşan
    "hollanda-lop": ("Haftada 1-2 tarama", "Sarkık kulak enfeksiyonu, diş kontrolü"),
    "aslan-bas": ("Haftada 2-3 tarama (yele)", "Tüy yumağı riski, yıkanmamalı"),
    "hollanda-cucesi": ("Haftada 1 tarama", "Diş uzaması, ürkek ve kırılgan yapı"),
    # Kemirgenler
    "suriye-hamsteri": ("Haftalık kafes temizliği", "Mutlaka tek başına yaşamalı; geniş kafes"),
    "cuce-hamster": ("Haftalık kafes temizliği", "Çok küçük ve hızlı; kaçma ve şeker hassasiyeti"),
    "ginepig": ("Haftalık temizlik, tırnak kesimi", "Yalnız kalmamalı; günlük C vitamini"),
    "sinsilla": ("Haftada 2-3 kez kum banyosu", "Sıcağa çok hassas (24 °C üstü tehlikeli); suyla yıkanmaz"),
    # Sürüngenler
    "leopar-geko": ("Haftalık terrarium temizliği", "Isı halısı ve nemli saklanma kutusu; kum altlık yok"),
    "sakalli-ejder": ("Günlük dışkı temizliği", "Güçlü UVB lamba ve sıcak bölge şart"),
    "misir-yilani": ("Haftalık temizlik, deri kontrolü", "Kaçmakta usta; kilitli kapak ve termostat"),
    "top-piton": ("Haftalık temizlik, nem takibi", "20-30 yıl ömür; haftalarca yememesi olağan olabilir"),
    "kirpikli-geko": ("Akşamları su püskürtme", "28 °C üstü tehlikeli; dikey terrarium"),
    # Balıklar
    "japon-baligi": ("Haftalık %25-30 su değişimi", "Fanusta yaşamaz; büyük akvaryum ve güçlü filtre"),
    "beta-baligi": ("Haftalık %25 su değişimi", "Isıtıcı şart; iki erkek aynı yere konmaz"),
    "lepistes": ("Haftalık %25 su değişimi", "Çok hızlı çoğalır; dişi-erkek dengesi"),
    "melek-baligi": ("Haftalık %25 su değişimi", "Uzun boylu akvaryum; küçük balıkları yiyebilir"),
    "neon-tetra": ("Haftalık %25 su değişimi", "En az 6-10'lu sürü; olgun ve yumuşak su"),
    # Kaplumbağalar
    "su-kaplumbagasi": ("Haftalık su değişimi, güçlü filtre", "UVB lamba ve kuru alan; asla doğaya bırakılmaz"),
    "kara-kaplumbagasi": ("Haftalık alan temizliği", "Koruma altında; doğadan alınmaz, kış uykusu dikkat ister"),
    "rus-kaplumbagasi": ("Haftalık zemin temizliği", "Derin kazma toprağı ve kuru ortam ister"),
    "misk-kaplumbagasi": ("Haftalık su değişimi", "Sığ su; ürkünce ısırabilir"),
    "harita-kaplumbagasi": ("Sık su değişimi, güçlü filtre", "Dişi çok büyür; su kalitesine çok hassas"),
}
