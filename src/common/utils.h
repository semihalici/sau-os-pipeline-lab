/*
 * utils.h — Proje geneli ortak sabitler, hata kodları, yüksek çözünürlüklü
 * zamanlama ve güvenli dize/uyuma yardımcıları.
 *
 * Tasarım notu: Tüm süre ölçümleri saat kaymalarından etkilenmemek için
 * CLOCK_MONOTONIC üzerinden yapılır; pthread_cond_timedwait son tarihleri
 * ise Linux ve macOS taşınabilirliği için CLOCK_REALTIME ile hesaplanır.
 */

#ifndef ORTAK_UTILS_H
#define ORTAK_UTILS_H

#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <time.h>

/* Sistem üst sınırları — bellek yerleşimini öngörülebilir tutar */
#define MAKS_TAMPON          16
#define MAKS_IS_PARCACIGI    128
#define MAKS_AD_UZUNLUK      32
#define MAKS_SATIR_UZUNLUK   512
#define MIN_IS_PARCACIGI     3

/* İşlev dönüş durum kodları */
typedef enum {
    DURUM_TAMAM             =  0,
    DURUM_DURDURULDU        =  1, /* Çalışma süresi doldu veya sinyal geldi */
    DURUM_KURBAN_GERI_CEKIL =  2, /* Kilitlenme kurtarma için geri çekilme */
    DURUM_HATA_ARG          = -1,
    DURUM_HATA_DOSYA        = -2,
    DURUM_HATA_SOZDIZIMI    = -3,
    DURUM_HATA_BELLEK       = -4,
    DURUM_HATA_SISTEM       = -5
} durum_kodu_t;

/*
 * Monotonik saatten nanosaniye cinsinden anlık zaman damgası döndürür.
 * Sistem saati değişse bile geriye gitmediği için bekleme ölçümünde güvenlidir.
 */
uint64_t zaman_ns(void);

/* Nanosaniye -> milisaniye ve saniye dönüşümleri */
double ns_to_ms(uint64_t ns);
double ns_to_sn(uint64_t ns);

/*
 * pthread_cond_timedwait için şimdiki zamandan `ek_ms` milisaniye sonrasına
 * karşılık gelen mutlak CLOCK_REALTIME timespec yapısını üretir.
 */
struct timespec zaman_gercek_ts_ekle_ms(unsigned int ek_ms);

/*
 * Milisaniye hassasiyetinde kesilebilir bekleme.
 *
 * Neden standart sleep() yerine nanosleep()?
 * C standardındaki sleep() yalnızca tam saniye kabul eder; oysa proje
 * yapılandırmaları ve deneyler 2 ms - 100 ms aralığında çalışmaktadır.
 * Uzun beklemeler küçük dilimlere bölünerek durdurma bayrağına hızlı yanıt verilir.
 *
 * Dönüş: normal biterse 0, durdurma bayrağı tetiklenirse 1.
 */
int guvenli_bekle_ms(unsigned int ms, const volatile sig_atomic_t *durdur_bayragi);

/* Satır sonu/başı boşlukları ve CR/LF karakterlerini yerinde temizler */
char *bosluk_kirp(char *metin);

/* Satır içinde "//" ile başlayan açıklama kısmını keser */
void yorum_temizle(char *satir);

/*
 * Metni katı biçimde tamsayıya çevirir (artık karakter ve taşmayı reddeder).
 * Başarılıysa 0, geçersizse -1 döndürür.
 */
int tam_sayi_oku(const char *metin, int *cikti);

/*
 * İş parçacığı yerel, kilitsiz hızlı sözde rastgele sayı üreteci (xorshift32).
 * Standart rand() içindeki küresel kilit çekişmesini önlemek için kullanılır.
 */
uint32_t hizli_rastgele(uint32_t *durum);

#endif /* ORTAK_UTILS_H */
