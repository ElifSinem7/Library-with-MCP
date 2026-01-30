# 📚 Akıllı Kütüphane Yönetim Sistemi

Modern ve kapsamlı bir kütüphane yönetim sistemi. **MCP (Model Context Protocol)** sunucusu ve **Streamlit** web arayüzü ile geliştirilmiştir.

## 🎯 Proje Hakkında

Bu proje, kütüphane yönetimini kolaylaştırmak ve modernize etmek için geliştirilmiş full-stack bir uygulamadır. Hem web arayüzü hem de MCP protokolü üzerinden kullanılabilir.

### 🌟 Temel Özellikler

#### 📖 Kitap Yönetimi
- Detaylı kitap ekleme ve düzenleme
- Gelişmiş arama ve filtreleme (başlık, yazar, tür, ISBN)
- ISBN validasyonu
- Kitap puanlama ve yorum sistemi
- Toplu kitap ekleme (bulk import)
- Popüler kitaplar ve trend analizi
- Stok takibi

#### 👥 Üye Yönetimi
- Üç farklı üyelik tipi: Standard, Premium, Öğrenci
- Kredi skoru sistemi (0-100)
- Üye aktivite takibi
- Otomatik bildirim sistemi
- Kişiselleştirilmiş kitap önerileri
- Email validasyonu

#### 📚 Ödünç Alma Sistemi
- Esnek ödünç süresi (7-30 gün)
- Ödünç süresi uzatma (maksimum 2 kez)
- Otomatik gecikme cezası hesaplama (2 TL/gün)
- Rezervasyon ve bekleme listesi
- Kitap müsaitlik kontrolü
- Eş zamanlı işlem yönetimi

#### 📊 Raporlama ve İstatistikler
- Gerçek zamanlı kütüphane istatistikleri
- Geciken kitaplar raporu
- Finansal raporlar ve ödeme takibi
- Popülerlik analizleri
- Üye aktivite raporları
- CSV formatında veri dışa aktarma

## 🏗️ Mimari

Proje iki ana bileşenden oluşur:

### 1. Streamlit Web Arayüzü
Kullanıcı dostu, modern bir web arayüzü:
- Üye paneli
- Kütüphaneci paneli
- İnteraktif grafikler ve tablolar
- Responsive tasarım

### 2. MCP Sunucusu
Model Context Protocol üzerinden erişilebilen 18 gelişmiş tool:
- Kitap işlemleri
- Üye yönetimi
- Ödünç alma/iade
- Raporlama
- Toplu işlemler

## 🚀 Kurulum

### Gereksinimler

- Python 3.10 veya üzeri
- pip paket yöneticisi

### Kurulum Adımları

#### 1. Projeyi İndirin

```bash
git clone https://github.com/ElifSinem7/Library-with-MCP.git
cd Library-with-MCP
```

#### 2. Sanal Ortam Oluşturun

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python -m venv venv
source venv/bin/activate
```

#### 3. Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

#### 4. Uygulamayı Başlatın

**Web Arayüzü:**
```bash
streamlit run app.py
```
Tarayıcınızda `http://localhost:8501` açılacaktır.

**MCP Sunucusu:**
```bash
python server.py
```

## 📱 Kullanım

### Demo Hesaplar

#### Üye Girişi
- **Üye 1:** `MEM000001` (Premium üye)
- **Üye 2:** `MEM000002` (Öğrenci üye)

#### Kütüphaneci Girişi
- **Kullanıcı Adı:** `admin`
- **Şifre:** `admin123`

### Web Arayüzü Özellikleri

**Üye Paneli:**
- Ana sayfa (istatistikler ve aktif kitaplar)
- Kitap arama ve filtreleme
- Kitaplarım (aktif ödünçler ve geçmiş)
- Kişiselleştirilmiş öneriler
- Bildirimler
- Profil yönetimi

**Kütüphaneci Paneli:**
- Kitap yönetimi (ekleme, düzenleme, silme)
- Üye yönetimi
- Ödünç işlemleri
- Geciken kitaplar takibi
- İstatistikler ve trendler
- Finansal raporlar
- Sistem ayarları

## 🤖 MCP (Model Context Protocol) Entegrasyonu

Proje, MCP protokolü üzerinden 18 farklı tool sunar. Bu sayede kütüphane işlemleri programatik olarak yönetilebilir.

### MCP Tools Listesi

#### Kitap İşlemleri
1. **add_book** - Yeni kitap ekleme
2. **search_books** - Gelişmiş arama (filtreler ve sıralama ile)
3. **get_book_details** - Kitap detaylarını görüntüleme
4. **get_all_books** - Tüm kitapları listeleme

#### Üye İşlemleri
5. **register_member** - Yeni üye kaydı
6. **get_member_profile** - Üye profili ve detayları
7. **get_all_members** - Tüm üyeleri listeleme

#### Ödünç İşlemleri
8. **borrow_book** - Kitap ödünç verme (kontroller ile)
9. **return_book** - Kitap iade (rating ve review ile)
10. **renew_loan** - Ödünç süresini uzatma

#### Rezervasyon İşlemleri
11. **reserve_book** - Müsait olmayan kitap için rezervasyon
12. **cancel_reservation** - Rezervasyonu iptal etme

#### Raporlama ve Analiz
13. **get_popular_books** - Popüler kitapları listeleme
14. **get_recommendations** - Üye için kişiselleştirilmiş öneriler
15. **get_library_stats** - Kütüphane genel istatistikleri
16. **get_overdue_report** - Geciken kitaplar raporu
17. **get_financial_report** - Finansal rapor (ödemeler ve cezalar)

#### Gelişmiş İşlemler
18. **bulk_import_books** - Toplu kitap ekleme (JSON array)
19. **export_data** - Veri dışa aktarma (CSV formatında)

### MCP Kullanım Örneği

MCP sunucusu üzerinden yapılabilecek işlem örnekleri:

```json
{
  "tool": "add_book",
  "parameters": {
    "isbn": "978-0-545-01022-1",
    "title": "Harry Potter ve Felsefe Taşı",
    "author": "J.K. Rowling",
    "genre": "Fantastik",
    "copies": 3
  }
}
```

```json
{
  "tool": "borrow_book",
  "parameters": {
    "isbn": "978-0-545-01022-1",
    "member_id": "MEM000001",
    "days": 14
  }
}
```

## 🗄️ Veritabanı

SQLite veritabanı kullanılarak geliştirilmiştir. Veritabanı otomatik olarak oluşturulur ve örnek verilerle doldurulur.

### Tablolar

- **books** - Kitap bilgileri
- **members** - Üye bilgileri
- **loans** - Ödünç alma kayıtları
- **reservations** - Rezervasyonlar
- **notifications** - Bildirimler
- **payments** - Ödeme kayıtları
- **activity_log** - Aktivite logları

### Örnek Veri

İlk çalıştırmada otomatik olarak eklenir:
- 5 örnek kitap (Harry Potter, Yüzüklerin Efendisi, 1984, vb.)
- 2 örnek üye (Premium ve Öğrenci)

## 🛠️ Kullanılan Teknolojiler

### Backend
- **Python 3.10+** - Ana programlama dili
- **aiosqlite** - Asenkron SQLite işlemleri
- **asyncio** - Asenkron programlama
- **json** - Veri formatı

### Frontend
- **Streamlit 1.28+** - Web arayüzü framework'ü
- **Plotly** - İnteraktif grafikler ve görselleştirme
- **Pandas** - Veri analizi ve tablo işlemleri

### Protokol
- **MCP (Model Context Protocol)** - Tool sunucusu protokolü

### Veritabanı
- **SQLite 3** - Gömülü veritabanı

## 📊 Sistem Özellikleri Detaylı

### Kredi Skoru Sistemi

Üyelerin kitap iade davranışlarına göre otomatik puan:
- ✅ Zamanında iade: +5 puan
- ⚠️ 1-3 gün gecikme: -5 puan
- ❌ 3+ gün gecikme: -10 puan
- 🚫 50'nin altında: Ödünç alma kısıtlaması

### Üyelik Tipleri ve Limitleri

| Özellik | Standard | Premium | Öğrenci |
|---------|----------|---------|---------|
| Maksimum Kitap | 3 | 5 | 3 |
| Ödünç Süresi | 14 gün | 30 gün | 14 gün |
| Yenileme Hakkı | 2 kez | 3 kez | 2 kez |
| Rezervasyon Önceliği | Normal | Yüksek | Normal |
| Üyelik Süresi | 1 yıl | 1 yıl | 6 ay |

### Gecikme Ceza Sistemi

- **Günlük Ceza:** 2 TL
- **Otomatik Hesaplama:** Evet
- **Ödeme Takibi:** Var
- **Kredi Skoru Etkisi:** Var

### Rezervasyon Sistemi

- Müsait olmayan kitaplar için rezervasyon yapılabilir
- FIFO (First In First Out) kuyruk sistemi
- Kitap müsait olduğunda otomatik bildirim
- 48 saat içinde ödünç alma hakkı
- Süre aşımında sonraki kişiye geçiş

## 📁 Proje Yapısı

```
Library-with-MCP/
│
├── 📄 app.py                    # Streamlit web arayüzü
├── 📄 server.py                 # MCP sunucusu
├── 📄 database.py               # Veritabanı işlemleri
├── 📄 utils.py                  # Yardımcı fonksiyonlar
│
├── 📄 requirements.txt          # Python bağımlılıkları
├── 📄 .gitignore               # Git ignore kuralları
├── 📄 README.md                # Dokümantasyon
│
└── 📁 advanced_library.db      # SQLite veritabanı (otomatik oluşur)
```

### Dosya Açıklamaları

**app.py**
- Streamlit web arayüzü
- Üye ve kütüphaneci panelleri
- Grafik ve görselleştirmeler
- Form ve input yönetimi

**server.py**
- MCP sunucusu
- 18 tool tanımı
- Tool handler fonksiyonları
- Otomatik örnek veri yükleme

**database.py**
- Tüm veritabanı işlemleri
- Asenkron CRUD operasyonları
- İş mantığı (business logic)
- Validasyonlar

**utils.py**
- ISBN validasyonu
- Email validasyonu
- Popülerlik skoru hesaplama
- Kitap bilgisi formatlama

## 🔐 Güvenlik Özellikleri

- ✅ Admin şifre koruması
- ✅ Üye ID validasyonu
- ✅ Email format kontrolü
- ✅ ISBN format doğrulama
- ✅ SQL injection koruması (parametreli sorgular)
- ✅ Aktivite logging sistemi
- ✅ Session state yönetimi

## 📈 Performans

- Asenkron veritabanı işlemleri
- İndekslenmiş sorgular
- Optimize edilmiş SQL sorguları
- Lazy loading

## 🚧 Gelecek Geliştirmeler

- [ ] E-posta bildirim sistemi (SMTP)
- [ ] SMS entegrasyonu
- [ ] QR kod ile hızlı ödünç alma
- [ ] Barkod okuyucu desteği
- [ ] Excel import/export
- [ ] Çoklu dil desteği (i18n)
- [ ] Dark mode
- [ ] Gelişmiş analitik dashboard
- [ ] RESTful API endpoint'leri
- [ ] Docker containerization


## 📧 İletişim

**Elif Sinem**
- GitHub: [@ElifSinem7](https://github.com/ElifSinem7)
- Proje: [Library-with-MCP](https://github.com/ElifSinem7/Library-with-MCP)

