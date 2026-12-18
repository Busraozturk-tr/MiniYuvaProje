-- =====================================================================
-- MİNİ YUVA - BAŞLANGIÇ VERİLERİ
-- schema.sql'den SONRA çalıştırın. Hayvanlar bilerek eklenmedi:
-- gerçek fotoğraflarıyla admin panelinden siz ekleyeceksiniz.
-- Admin hesabı için:  python scripts/admin_olustur.py
-- =====================================================================
USE mini_yuva;

-- Varsayılan barınak (IBAN bilgileri admin panelinden > Barınağım sayfasından girilir)
INSERT INTO barinaklar (id, ad, sehir, durum, aciklama) VALUES
(1, 'Mini Yuva Merkez Barınağı', 'Gaziantep', 'aktif', 'Mini Yuva platformunun ilk barınağı');

-- Bağış kategorileri ve aylık hedefler (admin panelinden değiştirilebilir)
INSERT INTO bagis_hedefleri (kategori, aylik_hedef, aciklama) VALUES
('barinak',   15000, 'Barınağın kira, ısınma, temizlik ve genel giderleri'),
('mama',      10000, 'Kedi ve köpek maması, yavru maması, özel diyet mamaları'),
('veteriner', 12000, 'Aşı, kısırlaştırma, tedavi ve acil müdahale giderleri');

-- İhtiyaç listesi (admin panelinden yönetilir)
INSERT INTO ihtiyaclar (baslik, aciklama, kategori, oncelik, barinak_id) VALUES
('Yavru kedi maması', 'Aylık yaklaşık 40 kg ihtiyaç var', 'mama', 'yuksek', 1),
('Battaniye ve havlu', 'Kış ayları için kulübelere', 'barinak', 'orta', 1),
('Karma aşı', 'Yeni gelen 12 köpek için', 'veteriner', 'yuksek', 1),
('Kedi kumu', 'Topaklanan, kokusuz', 'barinak', 'orta', 1);

-- Bakım rehberi yazıları
-- Yazım kuralı: boş satır = yeni paragraf, "## " = ara başlık, "- " = madde
INSERT INTO bakim_yazilari (kategori, baslik, slug, ozet, icerik) VALUES
('genel', 'Yeni Sahiplendim: İlk Hafta Rehberi', 'ilk-hafta-rehberi',
 'Yeni dostunuzun eve uyum sağladığı ilk günlerde nelere dikkat etmelisiniz?',
'Yeni bir eve gelmek hayvan için büyük bir değişikliktir. İlk hafta sabırlı olmak, uzun vadeli uyumun temelidir.

## Eve gelmeden önce
- Mama ve su kabı, yatak, tasma veya taşıma çantası hazır olsun.
- Kediler için kum kabı, köpekler için gezdirme saatleri belli olsun.
- Kablolar, zehirli bitkiler ve küçük nesneler ortadan kaldırılsın.

## İlk günler
Hayvanı evin tamamına hemen salmayın; önce sessiz bir oda verin. Saklanmak isterse zorlamayın. Barınakta yediği mamayı ilk hafta değiştirmeyin; mama değişikliği 7-10 gün içinde yavaş yavaş yapılmalıdır.

## Ne zaman veterinere gitmeli?
İlk hafta içinde genel bir kontrol yaptırmanız önerilir. İştahsızlık 24 saatten uzun sürerse, kusma veya ishal tekrarlarsa beklemeden veterinere başvurun.

## Takip sürecini unutmayın
Mini Yuva üzerinden sahiplendirdiğiniz dostunuz için 4 hafta boyunca haftalık fotoğraf ve kısa bir form göndermeniz gerekir. Yükleme tarihlerinizi panelinizden görebilirsiniz.'),

('kedi', 'Kedilerde Beslenme', 'kedilerde-beslenme',
 'Yaşa göre mama seçimi, su tüketimi ve kaçınılması gereken yiyecekler.',
'Kediler etçil hayvanlardır ve dengeli bir kedi maması ihtiyaçlarının büyük kısmını karşılar.

## Yaşa göre mama
- Yavru (0-12 ay): yavru kedi maması, günde 3-4 öğün.
- Yetişkin (1-7 yaş): yetişkin maması, günde 2 öğün.
- Yaşlı (7 yaş üstü): böbrek dostu, yaşlı kedi maması.

## Su tüketimi
Kediler az su içmeye eğilimlidir. Birden fazla su kabı koymak ve yaş mama eklemek su alımını artırır.

## Verilmemesi gerekenler
- Soğan, sarımsak, çikolata, üzüm
- Kemikli balık ve pişmiş kemik
- İnek sütü (çoğu yetişkin kedi laktozu sindiremez)

Mama miktarı için ambalajdaki tabloyu ve veterinerinizin önerisini esas alın.'),

('kedi', 'Kediler İçin Aşı ve Parazit Takvimi', 'kedi-asi-takvimi',
 'Kedinizin aşı ve parazit uygulamalarını takip etmek için genel bir çerçeve.',
'Aşı takvimi kedinin yaşına, sağlık geçmişine ve yaşam koşullarına göre veteriner tarafından belirlenir. Aşağıdaki bilgiler genel bir fikir vermek içindir.

## Temel uygulamalar
- İç ve dış parazit uygulaması aşılardan önce yapılır.
- Karma aşı (yavrularda genellikle birkaç doz halinde)
- Kuduz aşısı (ülkemizde yasal zorunluluktur)
- Yetişkinlikte yıllık tekrar aşıları

## Takip
Aşı karnesini saklayın ve bir sonraki aşı tarihini takviminize not edin. Mini Yuva''dan sahiplendirdiğiniz hayvanların aşı kayıtları profil sayfasında yer alır.'),

('kopek', 'Köpeklerde Tuvalet Eğitimi', 'kopeklerde-tuvalet-egitimi',
 'Sabır, düzen ve ödül: tuvalet eğitiminin üç temel taşı.',
'Tuvalet eğitimi yavru köpeklerde birkaç hafta, yetişkin köpeklerde ise genellikle daha kısa sürer.

## Düzen oluşturun
- Uyandıktan sonra, yemekten sonra ve oyundan sonra dışarı çıkarın.
- Her seferinde aynı noktaya götürün.
- Yemek saatlerini sabitleyin.

## Ödüllendirin
Doğru yere tuvaletini yaptığında hemen sözlü övgü ve küçük bir ödül verin. Kaza olduğunda cezalandırmayın; bu korkuya ve saklanmaya yol açar. Kokuyu enzimli bir temizleyiciyle iyice giderin.

## Ne zaman destek almalı?
Eğitimli bir köpekte ani tuvalet kazaları başlarsa idrar yolu enfeksiyonu gibi sağlık sorunları olabilir; veterinere danışın.'),

('kopek', 'Köpeklerde Egzersiz ve Yürüyüş', 'kopeklerde-egzersiz',
 'Köpeğinizin enerji seviyesine göre günlük hareket ihtiyacı.',
'Düzenli yürüyüş köpeğin hem fiziksel hem de zihinsel sağlığı için gereklidir.

## Ne kadar yürüyüş?
- Düşük enerjili köpekler: günde 2 kısa yürüyüş
- Orta enerjili köpekler: günde toplam 45-60 dakika
- Yüksek enerjili köpekler: uzun yürüyüş ve koşu, oyun

## Zihinsel uyarım
Koklama oyunları, mama bulmacaları ve kısa eğitim seansları köpeği yormanın en etkili yollarındandır.

Sıcak havalarda yürüyüşü sabah erken ya da akşam saatlerine kaydırın; asfaltın sıcaklığını elinizin tersiyle kontrol edin.'),

('kus', 'Muhabbet Kuşu Bakımı', 'muhabbet-kusu-bakimi',
 'Kafes düzeni, beslenme ve sosyalleşme hakkında temel bilgiler.',
'Muhabbet kuşları sosyal hayvanlardır ve ilgi gördüklerinde çok mutlu olurlar.

## Kafes
- Uçabilecek genişlikte, yatay çubuklu bir kafes seçin.
- Farklı kalınlıklarda doğal tüneklerle ayak sağlığını destekleyin.
- Kafesi cereyan almayan, doğrudan güneş görmeyen bir yere koyun.

## Beslenme
Kuş yeminin yanında taze yeşillik ve sebzeler verin. Avokado, çikolata ve tuzlu yiyecekler kuşlar için zararlıdır.

## Sosyalleşme
Her gün kafesin dışında, güvenli bir odada uçma zamanı tanıyın. Yalnız yaşayan bir kuş, daha fazla ilgiye ihtiyaç duyar.'),

('tavsan', 'Tavşan Bakımına Giriş', 'tavsan-bakimina-giris',
 'Tavşanlar sanıldığından daha fazla alan, saman ve ilgiye ihtiyaç duyar.',
'Tavşanlar 8-12 yıl yaşayabilen, sosyal ve meraklı hayvanlardır.

## Beslenme
- Beslenmenin temeli sınırsız kuru ottur (saman).
- Taze yeşillikler her gün verilmelidir.
- Pellet yem sınırlı miktarda olmalıdır.
- Havuç ve meyveler sadece ödül olarak, az miktarda verilmelidir.

## Yaşam alanı
Küçük bir kafes yeterli değildir; tavşanın her gün serbestçe zıplayıp koşabileceği güvenli bir alana ihtiyacı vardır. Kabloları koruma altına alın.

## Sağlık
Tavşanlarda dişler sürekli uzar; saman tüketimi dişlerin aşınmasına yardımcı olur. İştahsızlık tavşanlarda acil bir durumdur, beklemeden veterinere başvurun.');
