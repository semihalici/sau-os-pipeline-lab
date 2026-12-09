/*
 * izleyici_log.h — İş parçacığı güvenli, düşük çekişmeli olay günlüğü modülü.
 *
 * Üretim, tüketim, senkronizasyon (kilit alma/bırakma) ve kilitlenme olaylarını
 * satır karışması olmadan dosyaya ve/veya terminale yazar.
 */

#ifndef IZLEYICI_LOG_H
#define IZLEYICI_LOG_H

#include <pthread.h>
#include <stdint.h>
#include <stdio.h>

/* Olay sınıfları — ödevin zorunlu loglama kategorilerine birebir karşılık gelir */
typedef enum {
    OLAY_SISTEM      = 0,
    OLAY_URETIM      = 1,
    OLAY_TUKETIM     = 2,
    OLAY_KILIT_BEKLE = 3,
    OLAY_KILIT_AL    = 4,
    OLAY_KILIT_BIRAK = 5,
    OLAY_KILITLENME  = 6,
    OLAY_KURTARMA    = 7,
    OLAY_BLOKE_UYARI = 8
} olay_turu_t;

/* Terminal çıktı yoğunluğu */
typedef enum {
    LOG_SESSIZ  = 0, /* Yalnızca kilitlenme ve kritik sistem mesajları */
    LOG_OZET    = 1, /* Terminalde kilitlenme/uyarı/sistem; dosyada tüm olaylar */
    LOG_DETAYLI = 2  /* Hem terminalde hem dosyada tüm olaylar */
} log_seviyesi_t;

typedef struct {
    pthread_mutex_t yazma_kilidi;
    FILE           *dosya;
    char           *dosya_tamponu; /* 64 KB tamponlu yazım ile I/O yükünü düşürür */
    uint64_t        baslangic_ns;
    log_seviyesi_t  terminal_seviyesi;
    unsigned long   yazilan_satir;
} izleyici_log_t;

/* Loglayıcıyı başlatır; dosya_yolu NULL ise yalnızca terminale yazar */
int log_baslat(izleyici_log_t *log, const char *dosya_yolu,
               log_seviyesi_t seviye, uint64_t baslangic_ns);

/* Biçimli olay satırı kaydeder */
void log_olay(izleyici_log_t *log, olay_turu_t tur, const char *bicim, ...);

/* Tamponları diske boşaltır ve kaynakları serbest bırakır */
void log_kapat(izleyici_log_t *log);

#endif /* IZLEYICI_LOG_H */
