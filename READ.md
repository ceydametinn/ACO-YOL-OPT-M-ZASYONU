## Karınca Kolonisi Algoritması ile Yol Optimizasyonu (Streamlit + Google Maps API)

Bu proje, BLG307 – Yapay Zeka Sistemleri dersi kapsamında verilen  
**“Karınca Kolonisi Algoritması ile Yol Optimizasyonu (Streamlit + Google Maps API)”** ödevi için hazırlanmıştır.

**Seçilen Senaryo (Senaryo 5)**  
Çevre Bakanlığı’na ait birimler, **Ankara’daki 10 farklı göletten** su numunesi toplayacaktır.  
Zaman kısıtlı olduğundan, ekiplerin tüm göletleri bir kez ziyaret edip başlangıç noktasına dönen  
**en kısa rotayı** kullanması gerekmektedir.

Uygulama, göletlerin gerçek GPS koordinatlarını kullanarak,  
**Karınca Kolonisi Algoritması (ACO)** ile **Gezgin Satıcı Problemi (TSP)** çözümü üretir ve  
sonucu Streamlit tabanlı bir web arayüzü ile görselleştirir.

---

## Proje Yapısı

- `app.py`  
  - Streamlit web arayüzü.  
  - Kullanıcı parametre girişlerini alır, ACO’yu çalıştırır, sonucu grafik ve harita ile gösterir.

- `aco.py`  
  - Karınca Kolonisi Algoritması (Ant System) implementasyonu.  
  - Parametreler: α (alpha), β (beta), ρ (rho – buharlaşma), karınca sayısı, iterasyon sayısı, q (feromon katsayısı).  
  - Çıktılar:
    - En iyi rota (şehir/gölet indeksleri),
    - En kısa toplam mesafe (km),
    - İterasyonlara göre en iyi mesafe geçmişi (yakınsama grafiği için).

- `utils.py`  
  - Konum verilerini CSV’den okur (`name,lat,lon`).  
  - Haversine (kuş uçuşu) mesafesi ile mesafe matrisi oluşturur.  
  - Google Maps **Distance Matrix API** kullanarak sürüş mesafesi matrisini (driving distance) hesaplayabilir.

- `data/gps_goleler.csv`  
  - Senaryo 5 için Ankara’daki 10 göletin **gerçek GPS koordinatları** ve isimleri.  
  - Uygulama varsayılan olarak bu dosyayı kullanır.

- `data/goleler.csv`  
  - Düzlem koordinatlı örnek veri (x, y). İsteğe bağlı test amaçlıdır.

- `tsp_ga.py`  
  - Aynı problem için basit Genetik Algoritma (GA) tabanlı komut satırı çözümü.  
  - Projede ek karşılaştırma aracı olarak bırakılmıştır (zorunlu değil).

- `requirements.txt`  
  - Gerekli Python paketleri:
    - `streamlit`, `pydeck`, `pandas`, `numpy`, `requests`

---

## Kurulum (macOS / Linux)

1. Proje klasörüne girin:

cd "<PROJE_KLASÖRÜNÜN_YOLU>"2. (Önerilen) Sanal ortam oluşturun ve etkinleştirin:

python3 -m venv .venv
source .venv/bin/activate3. Gerekli paketleri yükleyin:

pip install -r requirements.txt---

## Google Maps API Anahtarı

Uygulama, iki farklı mesafe hesaplama modu kullanabilir:

- **Driving distance (araçla gerçek yol mesafesi)**  
  - Google Maps **Distance Matrix API** ile çalışır.  
  - Bunun için bir **API key** gerekir.
- **Haversine (kuş uçuşu) mesafesi**  
  - API key yoksa veya Distance Matrix isteği reddedilirse otomatik olarak bu moda geçer.

### Google Cloud tarafında yapılması gerekenler

Google Console’da (`https://console.cloud.google.com`):

1. Bir proje seçin/oluşturun.  
2. **APIs & Services → Library** bölümünde **Distance Matrix API**’yi **Enable** edin.  
3. **Billing**’i proje için aktif hale getirin (ücretsiz kota için de zorunlu).  
4. **APIs & Services → Credentials** altında bir **API key** oluşturun:
   - Test için en basiti:
     - Application restrictions: **None**  
     - API restrictions: **Don’t restrict key** veya en azından **Distance Matrix API** seçili olmalı.

### Anahtarı projede kullanma (öğrenci anahtarı gizli kalmalı)

Bu dosya **GitHub’a yüklenmemelidir**.

Proje klasöründe:

mkdir -p .streamlit
nano .streamlit/secrets.tomlİçeriği şu iki şekilde olabilir (ikisi de desteklenir):
l
GOOGLE_API_KEY = "BURAYA_SIZIN_ANAHTARINIZ"veya
l
[general]
GOOGLE_API_KEY = "BURAYA_SIZIN_ANAHTARINIZ"Kaydettikten sonra uygulama başlatıldığında formdaki **Google Maps API Key (opsiyonel)** alanı  
otomatik olarak bu anahtar ile doldurulur. İsterseniz alana elle de yazabilirsiniz.

---

## Uygulamayı Çalıştırma

Sanal ortam açıkken:

source .venv/bin/activate        # Eğer açık değilse
streamlit run app.pyTerminal, genelde `http://localhost:8501` adresini verecektir.  
Bu URL’yi tarayıcıda açarak arayüze ulaşabilirsiniz.

---

## Streamlit Arayüzünün Kullanımı

Arayüz üç ana bölümden oluşur:

1. **Veri ve API Ayarları**
   - **Konum CSV yolu**: Varsayılan olarak `data/gps_goleler.csv`.  
   - **Google Maps API Key (opsiyonel)**:
     - Eğer `secrets.toml` tanımlıysa otomatik doldurulur.
     - Boş bırakırsanız, mesafeler **haversine** ile hesaplanır.
     - Geçerli bir API key girerseniz, **Distance Matrix API** üzerinden **driving distance** alınır.

2. **ACO Parametreleri**
   - **Karınca sayısı**  
   - **Iterasyon sayısı**  
   - **Alpha (α)** – Feromon etkisi  
   - **Beta (β)** – Mesafe/saptama (heuristic) etkisi  
   - **Buharlaşma oranı (ρ)**  
   - **Q (feromon ekleme katsayısı)**  
   - İstenilen değerlere göre kaydırıcılarla ayarlanabilir.

3. **Sonuçlar**
   - **En kısa mesafe (km)**: ACO sonunda elde edilen en iyi tur uzunluğu.  
   - **Rota sırası**: Gölet isimleri, başlangıç ve bitiş göleti aynı olacak şekilde (kapalı tur).  
   - **Iterasyona göre en iyi mesafe grafiği**:
     - Her iterasyonda bulunan en iyi mesafeyi gösterir, algoritmanın yakınsamasını görselleştirir.  
   - **Harita üzerindeki rota**:
     - Ankara haritası üzerinde tüm göletler **kırmızı noktalar** ile gösterilir.
     - Noktaları birleştiren **mavi çizgiler** ACO’nun bulduğu en iyi rotayı temsil eder.  
   - **Rota CSV indir**:
     - `sıra,ad,lat,lon` formatında, adım adım rota bilgilerini içeren bir dosyayı indirmenizi sağlar.

---

## Kullanılan Karınca Kolonisi Algoritması (Kısaca)

- Başlangıçta tüm kenarlar için eşit feromon değeri atanır.  
- Her iterasyonda `N` adet karınca:
  - Bir başlangıç göletinden çıkıp, olasılıksal olarak diğer göletleri ziyaret eder.  
  - Bir sonraki gölet **feromon miktarı (τ^α)** ve **mesafe bilgisinin (1/d)^β** birleşimiyle seçilir.  
- Tüm karıncalar turlarını tamamladıktan sonra:
  - Kenarlardaki feromonlar **ρ oranında buharlaşır**.  
  - Kısa turlar üzerinde, **Toplam feromon artışı = Q / tur_uzunluğu** olacak şekilde feromon eklenir.  
- Bu süreç belirlenen iterasyon sayısı kadar devam eder.  
- En kısa tur ve toplam mesafe hafızada tutulur; arayüzde raporlanır.

---

## Değerlendirme Kriterleri ile İlişki

- **Veri Hazırlığı ve API Kullanımı**
  - Şehir/gölet listesi senaryoya uygun seçildi (`data/gps_goleler.csv`).  
  - Koordinatlar Google Maps üzerinden gerçek GPS değerleriyle alınmıştır.  
  - Driving distance için Distance Matrix API entegre edilmiştir (API key verildiğinde aktif).

- **ACO Algoritmasının Geliştirilmesi**
  - Karınca koloni yapısı, feromon güncellemesi ve buharlaşma oranı kodlanmıştır (`aco.py`).  
  - α, β, ρ, karınca sayısı, iterasyon, q gibi parametreler arayüzden değiştirilebilir yapıdadır.

- **Streamlit Arayüzü**
  - Uygulama parametre girişini, algoritma kontrolünü ve sonuçların grafik/harita ile  
    görsel olarak gösterilmesini destekler.  
  - Harita üzerinde rota çizimi ve iterasyon grafiği ile algoritmanın davranışı gözlemlenebilir.  
  - Rota CSV çıktısı alınarak dış sistemlerde (ör. saha planlaması) kullanılabilir.

- **GitHub Teslimi**
  - Bu README dosyası projeyi, kurulumu ve kullanımı ayrıntılı olarak açıklar.  
  - Gizli dosyalar (`.streamlit/secrets.toml`, `.venv/`) repoda tutulmaz.

---

## Çalıştırma Notları

- Eğer Google Distance Matrix isteği **`REQUEST_DENIED`** dönerse:
  - Distance Matrix API’nin etkin olduğundan,
  - Projeye bir billing hesabı bağlı olduğundan,
  - API key üzerinde çok kısıtlayıcı bir kural olmadığından (özellikle referer / IP kısıtlamaları),
  emin olun.  
- Bu durumda uygulama otomatik olarak haversine (kuş uçuşu) mesafesi ile çalışmaya devam eder;  
  ancak ideal durum, senaryo gereği **driving distance** kullanılmasıdır.
  
 2. (Önerilen) Sanal ortam oluşturun ve etkinleştirin:
python3 -m venv .venvsource .venv/bin/activate
3.Gerekli paketleri yükleyin:
pip install -r requirements.txt

GOOGLE MAPS API ANAHTARI
Uygulama, iki farklı mesafe hesaplama modu kullanabilir:
Driving distance (araçla gerçek yol mesafesi)
Google Maps Distance Matrix API ile çalışır.
Bunun için bir API key gerekir.
Haversine (kuş uçuşu) mesafesi
API key yoksa veya Distance Matrix isteği reddedilirse otomatik olarak bu moda geçer.

GOOGLE CLOUD TARAFINDA YAPILMASI GEREKENLER
Google Console’da (https://console.cloud.google.com):
Bir proje seçin/oluşturun.
APIs & Services → Library bölümünde Distance Matrix API’yi Enable edin.
Billing’i proje için aktif hale getirin (ücretsiz kota için de zorunlu).
APIs & Services → Credentials altında bir API key oluşturun:
Test için en basiti:
Application restrictions: None
API restrictions: Don’t restrict key veya en azından Distance Matrix API seçili olmalı.
Anahtarı projede kullanma (öğrenci anahtarı gizli kalmalı)
Bu dosya GitHub’a yüklenmemelidir.
Proje klasöründe:
mkdir -p .streamlitnano .streamlit/secrets.toml
İçeriği şu iki şekilde olabilir (ikisi de desteklenir):
GOOGLE_API_KEY = "BURAYA_SIZIN_ANAHTARINIZ"
veya
[general]GOOGLE_API_KEY = "BURAYA_SIZIN_ANAHTARINIZ"
Kaydettikten sonra uygulama başlatıldığında formdaki Google Maps API Key (opsiyonel) alanı
otomatik olarak bu anahtar ile doldurulur. İsterseniz alana elle de yazabilirsiniz.

UYGULAMAYI ÇALIŞTIRMA
Sanal ortam açıkken:
py
source .venv/bin/activate        # Eğer açık değilsestreamlit run app.py
Terminal, genelde http://localhost:8501 adresini verecektir.
Bu URL’yi tarayıcıda açarak arayüze ulaşabilirsiniz.

STREAMLIT ARAYÜZÜNÜN KULLANILMASI
Arayüz üç ana bölümden oluşur:
1.Veri ve API Ayarları
Konum CSV yolu: Varsayılan olarak data/gps_goleler.csv.
Google Maps API Key (opsiyonel):
Eğer secrets.toml tanımlıysa otomatik doldurulur.
Boş bırakırsanız, mesafeler haversine ile hesaplanır.
Geçerli bir API key girerseniz, Distance Matrix API üzerinden driving distance alınır.

2.ACO Parametreleri
Karınca sayısı
Iterasyon sayısı
Alpha (α) – Feromon etkisi
Beta (β) – Mesafe/saptama (heuristic) etkisi
Buharlaşma oranı (ρ)
Q (feromon ekleme katsayısı)
İstenilen değerlere göre kaydırıcılarla ayarlanabilir.

3.Sonuçlar
En kısa mesafe (km): ACO sonunda elde edilen en iyi tur uzunluğu.
Rota sırası: Gölet isimleri, başlangıç ve bitiş göleti aynı olacak şekilde (kapalı tur).
Iterasyona göre en iyi mesafe grafiği:
Her iterasyonda bulunan en iyi mesafeyi gösterir, algoritmanın yakınsamasını görselleştirir.
Harita üzerindeki rota:
Ankara haritası üzerinde tüm göletler kırmızı noktalar ile gösterilir.
Noktaları birleştiren mavi çizgiler ACO’nun bulduğu en iyi rotayı temsil eder.
Rota CSV indir:
sıra,ad,lat,lon formatında, adım adım rota bilgilerini içeren bir dosyayı indirmenizi sağlar.

KULLANILAN KARINCA KOLONİSİ ALGORİTMASI (kısaca)
Başlangıçta tüm kenarlar için eşit feromon değeri atanır.
Her iterasyonda N adet karınca:
Bir başlangıç göletinden çıkıp, olasılıksal olarak diğer göletleri ziyaret eder.
Bir sonraki gölet feromon miktarı (τ^α) ve mesafe bilgisinin (1/d)^β birleşimiyle seçilir.
Tüm karıncalar turlarını tamamladıktan sonra:
Kenarlardaki feromonlar ρ oranında buharlaşır.
Kısa turlar üzerinde, Toplam feromon artışı = Q / tur_uzunluğu olacak şekilde feromon eklenir.
Bu süreç belirlenen iterasyon sayısı kadar devam eder.
En kısa tur ve toplam mesafe hafızada tutulur; arayüzde raporlanır.

DEĞERLLENDİRME KRİTERLERİ İLE İLİŞKİ 
Veri Hazırlığı ve API Kullanımı
Şehir/gölet listesi senaryoya uygun seçildi (data/gps_goleler.csv).
Koordinatlar Google Maps üzerinden gerçek GPS değerleriyle alınmıştır.
Driving distance için Distance Matrix API entegre edilmiştir (API key verildiğinde aktif).
ACO Algoritmasının Geliştirilmesi
Karınca koloni yapısı, feromon güncellemesi ve buharlaşma oranı kodlanmıştır (aco.py).
α, β, ρ, karınca sayısı, iterasyon, q gibi parametreler arayüzden değiştirilebilir yapıdadır.

  Streamlit Arayüzü
Uygulama parametre girişini, algoritma kontrolünü ve sonuçların grafik/harita ile
görsel olarak gösterilmesini destekler.
Harita üzerinde rota çizimi ve iterasyon grafiği ile algoritmanın davranışı gözlemlenebilir.
Rota CSV çıktısı alınarak dış sistemlerde (ör. saha planlaması) kullanılabilir.

  GitHub Teslimi
Bu README dosyası projeyi, kurulumu ve kullanımı ayrıntılı olarak açıklar.
Gizli dosyalar (.streamlit/secrets.toml, .venv/) repoda tutulmaz.
Çalıştırma Notları
Eğer Google Distance Matrix isteği REQUEST_DENIED dönerse:
Distance Matrix API’nin etkin olduğundan,
Projeye bir billing hesabı bağlı olduğundan,
API key üzerinde çok kısıtlayıcı bir kural olmadığından (özellikle referer / IP kısıtlamaları),
emin olun.
Bu durumda uygulama otomatik olarak haversine (kuş uçuşu) mesafesi ile çalışmaya devam eder;
ancak ideal durum, senaryo gereği driving distance kullanılmasıdır.
```

