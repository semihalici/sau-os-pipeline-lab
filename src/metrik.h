/*
 * metrik.h — Performans, bekleme dağılımı, bloklanma, CPU ve kilitlenme
 * istatistiklerini toplayan telemetri modülü.
 *
 * Her iş parçacığı kendi metrik yuvasını kilit gerektirmeden günceller; böylece
 * ölçüm mekanizmasının kendisi senkronizasyon çekişmesine yol açmaz.
 */

#ifndef METRIK_H
#define METRIK_H

#include "common/utils.h"
#include "parser.h"

#include <pthread.h>
#include <stdint.h>
#include <sys/resource.h>

/* Algorithm R rezervuar örnekleme kapasitesi (medyan/p95 bekleme hesabı için) */
#define METRIK_ORNEK_KAPASITE 2048

typedef struct {
    unsigned long uretilen_oge;
    unsigned long tuketilen_oge;

    unsigned long kilit_bekleme_sayisi;
    uint64_t      kilit_bekleme_toplam_ns;

    unsigned long tampon_bekleme_sayisi;
    uint64_t      tampon_bekleme_toplam_ns;

    uint64_t      en_uzun_bloke_ns;
    unsigned long kurban_geri_cekilme;

    /* p50 ve p95 hesaplaması için yansız bekleme örneklemi (nanosaniye) */
    uint64_t      bekleme_ornekleri[METRIK_ORNEK_KAPASITE];
    unsigned long toplam_ornek_gorulen;
    int           ornek_adet;
    uint32_t      ornek_tohum;
} ip_metrik_t;

typedef struct {
    unsigned long toplam_ekleme;
    unsigned long toplam_cikarma;
    unsigned long dolu_bloke_sayisi;
    unsigned long bos_bloke_sayisi;
    unsigned long toplam_kilit_istegi;
    unsigned long toplam_kilit_alma;
    unsigned long cekismeli_kilit_alma;
    int           zirve_doluluk;
    int           zirve_bekleyen;

    /* Gözcü tarafından periyodik örneklenen ortalama doluluk oranı */
    double        doluluk_orani_toplam;
    unsigned long doluluk_ornek_sayisi;
} tampon_metrik_t;

typedef struct {
    pthread_mutex_t genel_kilit; /* Yalnızca gözcü ve kapanış özetleri için */

    ip_metrik_t     ip[MAKS_IS_PARCACIGI];
    int             ip_sayisi;

    tampon_metrik_t tampon[MAKS_TAMPON];
    int             tampon_sayisi;

    uint64_t        baslangic_ns;
    uint64_t        bitis_ns;

    struct rusage   cpu_baslangic;
    struct rusage   cpu_bitis;

    unsigned long   kilit_kilitlenmesi_sayisi;  /* Katman 1: Mutex AB-BA döngüsü */
    unsigned long   tampon_kilitlenmesi_sayisi; /* Katman 2: Tampon döngüsü */
    unsigned long   toplam_kurtarma_sayisi;
    unsigned long   bloke_uyari_sayisi;
} metrik_deposu_t;

/* Telemetri deposunu sıfırlar ve başlangıç zamanı / CPU referansını alır */
void metrik_baslat(metrik_deposu_t *depo, int ip_sayisi, int tampon_sayisi);

/* Deney sonu zaman ve CPU referansını kaydeder */
void metrik_bitir(metrik_deposu_t *depo);

/* Kaynakları serbest bırakır */
void metrik_yok_et(metrik_deposu_t *depo);

/* Bir iş parçacığının bekleme örneğini rezervuar örneklemesi ile kaydeder */
void metrik_bekleme_kaydet(ip_metrik_t *m, uint64_t bekleme_ns, int kilit_mi);

/* Gözcünün periyodik tampon doluluk örneğini kaydeder */
void metrik_doluluk_ornekle(metrik_deposu_t *depo, int tampon_id, int anlik_adet, int kapasite);

/* Gözcü kilitlenme/kurtarma/uyarı sayaçlarını güvenli biçimde artırır */
void metrik_kilitlenme_kaydet(metrik_deposu_t *depo, int tampon_duzeyi_mi);
void metrik_kurtarma_kaydet(metrik_deposu_t *depo);
void metrik_bloke_uyari_kaydet(metrik_deposu_t *depo);

/* Ayrıntılı performans raporunu ekrana yazar */
void metrik_rapor_yazdir(const metrik_deposu_t *depo, const yapilandirma_t *cfg,
                         const char *etiket);

/* Özet satırını CSV dosyasına ekler (dosya yoksa başlık satırını da yazar) */
int metrik_csv_ekle(const metrik_deposu_t *depo, const yapilandirma_t *cfg,
                    const char *csv_yolu, const char *etiket);

#endif /* METRIK_H */
