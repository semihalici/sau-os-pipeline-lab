# `sau-os-pipeline-lab` — Çoklu İş Parçacıklı Üretici-Tüketici ve Çift Katmanlı Kilitlenme Analiz Sistemi

**Sakarya Üniversitesi — Bilgisayar Mühendisliği Bölümü**  
**2026–2027 Güz İşletim Sistemleri Dersi Projesi**

---

## Proje Özeti

Bu proje, POSIX iş parçacıkları (`pthread`) üzerinde çalışan genelleştirilmiş bir **Üretici–Tüketici ve Ara-İşleyici (Data Pipeline)** eşzamanlılık motoru, **Çift Katmanlı Kaynak Tahsis Grafiği (RAG) / Bekleme Grafiği (WFG)** tabanlı gerçek zamanlı kilitlenme (deadlock) analizörü ve yüksek hassasiyetli performans telemetri sistemini içerir.

### Öne Çıkan Mimari Özellikler
- **Monotonik Çift İmleçli Dairesel Tamponlar (`ring_kanal.c`):** Linux `kfifo` yaklaşımından esinlenen 64 bit monotonik `yazma_imleci / okuma_imleci` yapısı ile yapılandırmadan okunan herhangi bir ad ve boyutta paylaşılan dairesel kuyruklar oluşturur.
- **İzlenebilir ve Kesilebilir Kilit Mekanizması:** Standart `pthread_mutex_t` ve `pthread_cond_t` üzerine kurulu mantıksal tampon kilidi; karşılıklı dışlamayı (mutual exclusion), kilit çekişmesi sayımını ve yapay kilitlenme deneyinde (Deney 3) kurban geri çekilmesi (victim rollback) ile güvenli kurtarmayı destekler.
- **Çift Katmanlı Kilitlenme Gözcüsü (`gozcu_rag.c`):**
  1. **Katman 1 (Kilit Düzeyi WFG):** Tutulan ve beklenen tampon kilitlerinden Bekleme Grafiği çıkarır; **Coffman–Elphick–Shoshani Grafik İndirgeme (Sink Peeling)** ve **Floyd Kaplumbağa-Tavşan** yürüyüşü ile tam döngü yolunu (ör. `C1 --[Kilit:B]--> C3 --[Kilit:A]--> C1`) tespit eder.
  2. **Katman 2 (Tampon Düzeyi Kanal Döngüsü):** Tüm tüketicileri başka bir dolu tamponda bloke olmuş tamponlar arasındaki döngüsel bağımlılıkları aynı indirgeme motoruyla yakalar.
  3. **Darboğaz ve Çekişme İzleme:** Döngüsel olmayan uzun bloklanmaları (ör. Deney 4 darboğazı) kilitlenmeden ayırt ederek raporlar.
- **Sonlu Durumlu Mini Lexer Ayrıştırıcısı (`parser.c`):** Satırları token akışına dönüştürüp üç geçişte doğrular; `//` yorumlarını temizler, en az 3 iş parçacığı kuralını ve tampon-bağlantı tutarlılığını katı biçimde denetler.
- **Yansız Bekleme Dağılımı ve CPU Telemetrisi (`metrik.c`):** `CLOCK_MONOTONIC` zamanlaması, Algorithm R rezervuar örneklemesi ile medyan (`p50`) ve `p95` bekleme süreleri, `getrusage()` ile süreç CPU kullanımı ve CSV dışa aktarımı sunar.

---

## Dizin Düzeni

```text
sau-os-pipeline-lab/
├── Makefile                     # Linux ve macOS uyumlu C11/POSIX derleme dosyası
├── README.md                    # Proje dokümantasyonu
├── configs/                     # Örnek ve 5 resmi deney yapılandırma dosyası
│   ├── ornek.cfg
│   ├── deney1_dusuk_yuk.cfg
│   ├── deney2_yuksek_yuk.cfg
│   ├── deney3_kilitlenme.cfg
│   ├── deney4_darbogaz.cfg
│   └── deney5_dongusel.cfg
├── src/
│   ├── main.c                   # CLI ve simülasyon yaşam döngüsü orkestrasyonu
│   ├── producer.c / producer.h  # Üretici iş parçacığı rutini
│   ├── consumer.c / consumer.h  # Tüketici ve ara-işleyici (B>C3>A) + Deney 3 modu
│   ├── ring_kanal.c / .h        # Paylaşılan sınırlı dairesel tampon ve izlenen kilit
│   ├── gozcu_rag.c / .h         # Çift Katmanlı RAG/WFG kilitlenme analizörü
│   ├── parser.c / .h            # İki geçişli yapılandırma ayrıştırıcısı
│   ├── izleyici_log.c / .h      # 64 KB tamponlu iş parçacığı güvenli olay günlüğü
│   ├── metrik.c / .h            # Performans, p50/p95 bekleme, CPU ve CSV modülü
│   └── common/
│       ├── utils.c              # Monotonik saat, nanosleep, dize ve PRNG yardımcıları
│       └── utils.h              # Ortak sabitler ve durum kodları
├── tests/
│   └── birim_test.c             # Ayrıştırıcı, tampon bütünlüğü ve RAG/WFG testleri
├── scripts/
│   └── deneyleri_kos.sh         # 5 resmi 60 saniyelik deneyi sırayla çalıştırır
├── outputs/                     # Uygulama terminal çıktıları ve deney CSV özeti
└── docs/
    └── REPORT.pdf               # 6–10 sayfalık kaynak kodsuz teknik rapor
```

---

## Derleme ve Çalıştırma

### 1. Derleme
```bash
make
```
Derleme sonucunda `bin/pipeline_lab` çalıştırılabilir dosyası üretilir (`-std=c11 -Wall -Wextra -Werror -O2 -pthread`).

### 2. Birim Testlerini Çalıştırma
```bash
make test
```

### 3. Tek Bir Yapılandırma Dosyasıyla Çalıştırma
```bash
# Ödev yönergesindeki örnek yapılandırma (ayrıntılı log ile)
./bin/pipeline_lab configs/ornek.cfg -v

# Olay günlüğünü dosyaya kaydederek çalıştırma
./bin/pipeline_lab configs/deney1_dusuk_yuk.cfg -l outputs/deney1.log -c outputs/sonuc.csv -e "Deney 1"

# Yapay kilitlenme modu — kurtarma açık (varsayılan) veya kapalı (-r 0)
./bin/pipeline_lab configs/deney3_kilitlenme.cfg -k -r 1
./bin/pipeline_lab configs/deney3_kilitlenme.cfg -k -r 0 -t 10
```

### 4. Tüm 60 Saniyelik Resmi Deneyleri Çalıştırma
```bash
./scripts/deneyleri_kos.sh
```

---

## Komut Satırı Seçenekleri

| Seçenek | Açıklama |
| :--- | :--- |
| `-k`, `--kilitlenme-modu` | Ara işleyicilerde zıt kilit sırası (yapay AB-BA kilitlenme) modunu etkinleştirir |
| `-r 0\|1`, `--kurtarma=0\|1` | Kilitlenme tespit edildiğinde kurban geri çekilmesini açar/kapatır (varsayılan: `1`) |
| `-l DOSYA`, `--log=DOSYA` | Üretim, tüketim, kilit ve kilitlenme olaylarını ayrıntılı olarak dosyaya yazar |
| `-v`, `--detayli` | Tüm olayları terminale de yazdırır |
| `-q`, `--sessiz` | Terminalde yalnızca kilitlenme olaylarını ve kapanış özetini gösterir |
| `-c DOSYA`, `--csv=DOSYA` | Deney özet metriklerini CSV satırı olarak ekler |
| `-e AD`, `--etiket=AD` | Rapor ve CSV çıktısı için deney başlığı belirler |
| `-t SN`, `--sure=SN` | Yapılandırma dosyasındaki `t` çalışma süresini geçersiz kılar |

---

## Resmi 60 Saniyelik Deney Sonuçları (`outputs/deney_sonuclari.csv`)

| Deney (`t:60 sn`) | Üretim / Tüketim | Verim (öğe/sn) | Ort. Bekleme (ms) | p50 / p95 (ms) | Bloke Oranı | Kilit Çekişme | Tampon Doluluk | CPU % | Kilitlenme (Sıklık) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Deney 1: Düşük Yük** | 9.924 / 9.921 | 165,2 | 0,44 | 0,04 / 1,89 | %0,10 | %0,98 | %46,3 | %0,72 | **0** (0,00/sn) |
| **Deney 2: Yüksek Yük** | 50.354 / 50.340 | 838,7 | 0,13 | 0,04 / 0,55 | %0,05 | %3,47 | %60,8 | %2,60 | **0** (0,00/sn) |
| **Deney 3: Kilitlenme** | 827 / 817 | 13,8 | 43,15 | 22,53 / 110,0 | %85,44 | %92,99 | %98,6 | %1,48 | **2.409** (40,10/sn) |
| **Deney 4: Darboğaz** | 3.607 / 3.607 | 60,1 | 131,17 | 79,25 / 408,6 | %65,64 | %3,98 | %0,7 | %1,10 | **0** (0,00/sn) |
| **Deney 5: Döngüsel Bağ.** | 2.735 / 2.735 | 45,5 | 197,27 | 108,88 / 725,5 | %78,16 | %1,15 | %0,4 | %0,94 | **0** (0,00/sn) |

> **Ek Doğrulama (Deney 3b — Kurtarma Kapalı, 10 sn):** İlk AB-BA kilitlenmesi `0,030 sn`'de yakalanmış, tüm 9 iş parçacığı bloke olmuş (`%99,85`), tüketim `0` öğede kalmış ve süre sonunda kilitlenmeden güvenle kapanmıştır.

---

## Teknik Raporu Yeniden Üretme

Yeni grup üyeleri eklendiğinde kapak sayfası güncellenmiş 9 sayfalık (kaynak kod içermeyen) PDF raporunu tek komutla yeniden oluşturabilirsiniz:
```bash
python3 scripts/rapor_uret.py --uyeler "Semih Alıcı" "Üye 2 Ad Soyad" "Üye 3 Ad Soyad"
```

