/*
 * ring_kanal.h — Paylaşılan sınırlı dairesel tampon (Bounded Ring Buffer) ve
 * izlenebilir/kesilebilir karşılıklı dışlama kilidi arayüzü.
 *
 * Her tampon, standart pthread_mutex_t ve pthread_cond_t üzerine kurulu
 * izlenebilir bir mantıksal kilit taşır. Böylece:
 *   1. Tampon erişimlerinde kesin karşılıklı dışlama (mutual exclusion) sağlanır.
 *   2. Kilit çekişmesi, bekleme süresi ve sahip iş parçacığı RAG'a yansıtılır.
 *   3. Yapay AB-BA kilitlenme deneyinde (Deney 3) gözcü tarafından seçilen kurban
 *      iş parçacığı kilit beklemesinden güvenle çıkarılarak sistem kurtarılabilir.
 */

#ifndef RING_KANAL_H
#define RING_KANAL_H

#include "common/utils.h"
#include "gozcu_rag.h"
#include "izleyici_log.h"
#include "metrik.h"

#include <pthread.h>

typedef struct {
    int             id;
    char            ad[MAKS_AD_UZUNLUK];
    int            *veri;          /* Dinamik dairesel kuyruk dizisi */
    int             kapasite;
    uint64_t        okuma_imleci;  /* Linux kfifo benzeri monotonik okuma sayacı */
    uint64_t        yazma_imleci;  /* Monotonik yazma sayacı; doluluk = yazma - okuma */

    /* Senkronizasyon ve izlenebilir kilit alanı */
    pthread_mutex_t ic_kilit;        /* Yalnızca kısa iç durum geçişlerini korur */
    pthread_cond_t  kilit_kosul;     /* Mantıksal tampon kilidi bekleyenler */
    pthread_cond_t  bos_degil_kosul; /* Tampon boşken bekleyen tüketiciler */
    pthread_cond_t  dolu_degil_kosul;/* Tampon doluyken bekleyen üreticiler */

    int             kilit_tutulu;
    int             sahip_tid;
    int             bekleyen_kilit_sayisi;

    tampon_metrik_t *metrik;         /* Bu tampona ait metrik yuvası */
} ring_kanal_t;

/* Tamponu tahsis eder ve senkronizasyon nesnelerini başlatır */
int  kanal_olustur(ring_kanal_t *k, int id, const char *ad, int kapasite,
                   tampon_metrik_t *metrik);

/* Bellek ve senkronizasyon nesnelerini serbest bırakır */
void kanal_yok_et(ring_kanal_t *k);

/*
 * Normal mod: Tampona öğe ekler (doluysa yer açılana kadar bloke olur).
 * Dönüş: DURUM_TAMAM veya DURUM_DURDURULDU.
 */
int  kanal_ekle(ring_kanal_t *k, int deger, int tid, const char *ip_ad,
                ip_metrik_t *ip_metrik, gozcu_rag_t *rag, izleyici_log_t *log,
                const volatile sig_atomic_t *durdur);

/*
 * Normal mod: Tampondan öğe çıkarır (boşsa veri gelene kadar bloke olur).
 * Dönüş: DURUM_TAMAM veya DURUM_DURDURULDU.
 */
int  kanal_cikar(ring_kanal_t *k, int *deger_cikti, int tid, const char *ip_ad,
                 ip_metrik_t *ip_metrik, gozcu_rag_t *rag, izleyici_log_t *log,
                 const volatile sig_atomic_t *durdur);

/*
 * İleri düzey açık kilit yönetimi (Deney 3 yapay kilitlenme senaryosu için).
 * kanal_kilit_al, kurban seçimi durumunda DURUM_KURBAN_GERI_CEKIL döndürür.
 */
int  kanal_kilit_al(ring_kanal_t *k, int tid, const char *ip_ad,
                    ip_metrik_t *ip_metrik, gozcu_rag_t *rag, izleyici_log_t *log,
                    const volatile sig_atomic_t *durdur);

void kanal_kilit_birak(ring_kanal_t *k, int tid, const char *ip_ad,
                       gozcu_rag_t *rag, izleyici_log_t *log);

/* Çağıranın kilidi zaten tuttuğu durumda kilitsiz/hızlı ekleme-çıkarma denemesi */
int  kanal_kilitli_cikar_dene(ring_kanal_t *k, int *deger_cikti, int *doluluk_cikti);
int  kanal_kilitli_ekle_dene(ring_kanal_t *k, int deger, int *doluluk_cikti);

/* Kapanış veya kurban kurtarma için bekleyen tüm iş parçacıklarını uyandırır */
void kanal_tumunu_uyandir(ring_kanal_t *k);
void kanal_kilit_bekleyenleri_uyandir(ring_kanal_t *k);

/* Gözcünün periyodik doluluk sorgusu için güvenli anlık okuma */
int  kanal_anlik_doluluk(ring_kanal_t *k, int *kapasite_cikti);

#endif /* RING_KANAL_H */
