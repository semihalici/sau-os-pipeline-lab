/*
 * ring_kanal.c — Paylaşılan sınırlı dairesel tampon ve izlenebilir kilit
 * gerçekleştirimi.
 */

#define _XOPEN_SOURCE 700

#include "ring_kanal.h"

#include <errno.h>
#include <stdlib.h>
#include <string.h>

/* Koşul değişkeni zaman aşımı dilimi (ms): kapanış ve kurtarmaya hızlı tepki */
#define KOSUL_DILIM_MS 20

/* Monotonik çift imleçten anlık tampon doluluğunu hesaplar (daima tutarlı) */
static inline int kanal_doluluk_ic(const ring_kanal_t *k) {
    return (int)(k->yazma_imleci - k->okuma_imleci);
}

static inline void kanal_it_ic(ring_kanal_t *k, int deger) {
    k->veri[k->yazma_imleci % (uint64_t)k->kapasite] = deger;
    k->yazma_imleci++;
}

static inline int kanal_cek_ic(ring_kanal_t *k) {
    int val = k->veri[k->okuma_imleci % (uint64_t)k->kapasite];
    k->okuma_imleci++;
    return val;
}

int kanal_olustur(ring_kanal_t *k, int id, const char *ad, int kapasite,
                  tampon_metrik_t *metrik) {
    if (k == NULL || ad == NULL || kapasite <= 0) {
        return DURUM_HATA_ARG;
    }

    memset(k, 0, sizeof(*k));
    k->veri = (int *)calloc((size_t)kapasite, sizeof(int));
    if (k->veri == NULL) {
        return DURUM_HATA_BELLEK;
    }

    k->id = id;
    snprintf(k->ad, sizeof(k->ad), "%s", ad);
    k->kapasite = kapasite;
    k->sahip_tid = -1;
    k->metrik = metrik;

    if (pthread_mutex_init(&k->ic_kilit, NULL) != 0) {
        free(k->veri);
        return DURUM_HATA_SISTEM;
    }
    if (pthread_cond_init(&k->kilit_kosul, NULL) != 0 ||
        pthread_cond_init(&k->bos_degil_kosul, NULL) != 0 ||
        pthread_cond_init(&k->dolu_degil_kosul, NULL) != 0) {
        pthread_mutex_destroy(&k->ic_kilit);
        free(k->veri);
        return DURUM_HATA_SISTEM;
    }

    return DURUM_TAMAM;
}

void kanal_yok_et(ring_kanal_t *k) {
    if (k == NULL) {
        return;
    }
    pthread_cond_destroy(&k->dolu_degil_kosul);
    pthread_cond_destroy(&k->bos_degil_kosul);
    pthread_cond_destroy(&k->kilit_kosul);
    pthread_mutex_destroy(&k->ic_kilit);
    free(k->veri);
    k->veri = NULL;
}

/*
 * Dahili yardımcı: `ic_kilit` HALİHAZIRDA tutulurken mantıksal tampon kilidini alır.
 * Başarıda 0 (DURUM_TAMAM) döner ve `ic_kilit` tutulmaya devam eder.
 * Kesinti veya kurban geri çekilmesinde hata kodu döner ve `ic_kilit` hâlâ tutuludur.
 */
static int ic_mantiksal_kilit_al(ring_kanal_t *k, int tid,
                                 ip_metrik_t *ip_metrik, gozcu_rag_t *rag,
                                 const volatile sig_atomic_t *durdur,
                                 int *cekisme_oldu_cikti) {
    int cekisme = 0;
    uint64_t bekle_bas = 0;

    if (k->metrik != NULL) {
        k->metrik->toplam_kilit_istegi++;
    }

    if (k->kilit_tutulu) {
        cekisme = 1;
        bekle_bas = zaman_ns();
        k->bekleyen_kilit_sayisi++;
        if (k->metrik != NULL) {
            k->metrik->cekismeli_kilit_alma++;
            if (k->bekleyen_kilit_sayisi > k->metrik->zirve_bekleyen) {
                k->metrik->zirve_bekleyen = k->bekleyen_kilit_sayisi;
            }
        }
        /* RAG üzerinde istek kenarı (T -> R) aç */
        rag_kilit_bekle(rag, tid, k->id);
    }

    while (k->kilit_tutulu) {
        if (durdur != NULL && *durdur) {
            if (cekisme) {
                k->bekleyen_kilit_sayisi--;
                uint64_t sure = zaman_ns() - bekle_bas;
                metrik_bekleme_kaydet(ip_metrik, sure, 1);
                rag_calisiyor(rag, tid);
            }
            return DURUM_DURDURULDU;
        }

        if (rag_kurban_kontrol_ve_temizle(rag, tid)) {
            if (cekisme) {
                k->bekleyen_kilit_sayisi--;
                uint64_t sure = zaman_ns() - bekle_bas;
                metrik_bekleme_kaydet(ip_metrik, sure, 1);
                rag_calisiyor(rag, tid);
            }
            return DURUM_KURBAN_GERI_CEKIL;
        }

        struct timespec son_tarih = zaman_gercek_ts_ekle_ms(KOSUL_DILIM_MS);
        pthread_cond_timedwait(&k->kilit_kosul, &k->ic_kilit, &son_tarih);
    }

    if (cekisme) {
        k->bekleyen_kilit_sayisi--;
        uint64_t sure = zaman_ns() - bekle_bas;
        metrik_bekleme_kaydet(ip_metrik, sure, 1);
    }

    /* Mantıksal kilidi devral ve RAG'da tahsis kenarına (R -> T) çevir */
    k->kilit_tutulu = 1;
    k->sahip_tid = tid;
    if (k->metrik != NULL) {
        k->metrik->toplam_kilit_alma++;
    }
    rag_kilit_alindi(rag, tid, k->id);

    if (cekisme_oldu_cikti != NULL) {
        *cekisme_oldu_cikti = cekisme;
    }
    return DURUM_TAMAM;
}

static void ic_mantiksal_kilit_birak(ring_kanal_t *k, int tid, gozcu_rag_t *rag) {
    if (k->kilit_tutulu && k->sahip_tid == tid) {
        k->kilit_tutulu = 0;
        k->sahip_tid = -1;
        rag_kilit_birakildi(rag, tid, k->id);
        pthread_cond_signal(&k->kilit_kosul);
    }
}

int kanal_kilit_al(ring_kanal_t *k, int tid, const char *ip_ad,
                   ip_metrik_t *ip_metrik, gozcu_rag_t *rag, izleyici_log_t *log,
                   const volatile sig_atomic_t *durdur) {
    if (k == NULL) {
        return DURUM_HATA_ARG;
    }

    int cekisme = 0;
    pthread_mutex_lock(&k->ic_kilit);
    int durum = ic_mantiksal_kilit_al(k, tid, ip_metrik, rag, durdur, &cekisme);
    pthread_mutex_unlock(&k->ic_kilit);

    if (durum == DURUM_TAMAM && log != NULL) {
        log_olay(log, OLAY_KILIT_AL, "Is parcacigi %s, Kilit:%s kilidini aldi%s",
                 ip_ad, k->ad, cekisme ? " (cekismeli)" : "");
    }
    return durum;
}

void kanal_kilit_birak(ring_kanal_t *k, int tid, const char *ip_ad,
                       gozcu_rag_t *rag, izleyici_log_t *log) {
    if (k == NULL) {
        return;
    }

    pthread_mutex_lock(&k->ic_kilit);
    ic_mantiksal_kilit_birak(k, tid, rag);
    pthread_mutex_unlock(&k->ic_kilit);

    if (log != NULL) {
        log_olay(log, OLAY_KILIT_BIRAK, "Is parcacigi %s, Kilit:%s kilidini birakti",
                 ip_ad, k->ad);
    }
}

int kanal_kilitli_cikar_dene(ring_kanal_t *k, int *deger_cikti, int *doluluk_cikti) {
    int basarili = 0;
    pthread_mutex_lock(&k->ic_kilit);
    if (kanal_doluluk_ic(k) > 0) {
        int cekilen = kanal_cek_ic(k);
        if (deger_cikti != NULL) {
            *deger_cikti = cekilen;
        }
        int guncel = kanal_doluluk_ic(k);
        if (k->metrik != NULL) {
            k->metrik->toplam_cikarma++;
        }
        if (doluluk_cikti != NULL) {
            *doluluk_cikti = guncel;
        }
        pthread_cond_signal(&k->dolu_degil_kosul);
        basarili = 1;
    }
    pthread_mutex_unlock(&k->ic_kilit);
    return basarili;
}

int kanal_kilitli_ekle_dene(ring_kanal_t *k, int deger, int *doluluk_cikti) {
    int basarili = 0;
    pthread_mutex_lock(&k->ic_kilit);
    if (kanal_doluluk_ic(k) < k->kapasite) {
        kanal_it_ic(k, deger);
        int guncel = kanal_doluluk_ic(k);
        if (k->metrik != NULL) {
            k->metrik->toplam_ekleme++;
            if (guncel > k->metrik->zirve_doluluk) {
                k->metrik->zirve_doluluk = guncel;
            }
        }
        if (doluluk_cikti != NULL) {
            *doluluk_cikti = guncel;
        }
        pthread_cond_signal(&k->bos_degil_kosul);
        basarili = 1;
    }
    pthread_mutex_unlock(&k->ic_kilit);
    return basarili;
}

int kanal_ekle(ring_kanal_t *k, int deger, int tid, const char *ip_ad,
               ip_metrik_t *ip_metrik, gozcu_rag_t *rag, izleyici_log_t *log,
               const volatile sig_atomic_t *durdur) {
    if (k == NULL) {
        return DURUM_HATA_ARG;
    }

    int yeni_doluluk = 0;
    int cekisme = 0;

    pthread_mutex_lock(&k->ic_kilit);

    for (;;) {
        if (durdur != NULL && *durdur) {
            pthread_mutex_unlock(&k->ic_kilit);
            return DURUM_DURDURULDU;
        }

        int durum = ic_mantiksal_kilit_al(k, tid, ip_metrik, rag, durdur, &cekisme);
        if (durum != DURUM_TAMAM) {
            pthread_mutex_unlock(&k->ic_kilit);
            return durum;
        }

        if (kanal_doluluk_ic(k) < k->kapasite) {
            /* Kritik bölge: monotonik yazma imleci ile güvenli ekleme */
            kanal_it_ic(k, deger);
            yeni_doluluk = kanal_doluluk_ic(k);

            if (k->metrik != NULL) {
                k->metrik->toplam_ekleme++;
                if (yeni_doluluk > k->metrik->zirve_doluluk) {
                    k->metrik->zirve_doluluk = yeni_doluluk;
                }
            }

            /* Veri bekleyen tüketiciyi işaretle; mantıksal kilidi log sonrası bırak */
            pthread_cond_signal(&k->bos_degil_kosul);
            pthread_mutex_unlock(&k->ic_kilit);

            if (log != NULL) {
                log_olay(log, OLAY_KILIT_AL, "Is parcacigi %s, Kilit:%s kilidini aldi",
                         ip_ad, k->ad);
                log_olay(log, OLAY_URETIM,
                         "Is parcacigi %s -> %s tamponuna oge=%d ekledi (doluluk: %d/%d)",
                         ip_ad, k->ad, deger, yeni_doluluk, k->kapasite);
                log_olay(log, OLAY_KILIT_BIRAK, "Is parcacigi %s, Kilit:%s kilidini birakti",
                         ip_ad, k->ad);
            }

            pthread_mutex_lock(&k->ic_kilit);
            ic_mantiksal_kilit_birak(k, tid, rag);
            pthread_mutex_unlock(&k->ic_kilit);
            return DURUM_TAMAM;
        }

        /*
         * Tampon dolu: tüketicilerin kilidi alıp yer açabilmesi için mantıksal
         * kilidi atomik olarak bırakıp koşul değişkeninde uykuya geçiyoruz.
         */
        ic_mantiksal_kilit_birak(k, tid, rag);
        if (k->metrik != NULL) {
            k->metrik->dolu_bloke_sayisi++;
        }
        rag_tampon_bekle(rag, tid, k->id, 1);

        uint64_t bek_bas = zaman_ns();
        while (kanal_doluluk_ic(k) >= k->kapasite) {
            if (durdur != NULL && *durdur) {
                metrik_bekleme_kaydet(ip_metrik, zaman_ns() - bek_bas, 0);
                rag_calisiyor(rag, tid);
                pthread_mutex_unlock(&k->ic_kilit);
                return DURUM_DURDURULDU;
            }
            struct timespec son_tarih = zaman_gercek_ts_ekle_ms(KOSUL_DILIM_MS);
            pthread_cond_timedwait(&k->dolu_degil_kosul, &k->ic_kilit, &son_tarih);
        }
        metrik_bekleme_kaydet(ip_metrik, zaman_ns() - bek_bas, 0);
        rag_calisiyor(rag, tid);
    }
}

int kanal_cikar(ring_kanal_t *k, int *deger_cikti, int tid, const char *ip_ad,
                ip_metrik_t *ip_metrik, gozcu_rag_t *rag, izleyici_log_t *log,
                const volatile sig_atomic_t *durdur) {
    if (k == NULL || deger_cikti == NULL) {
        return DURUM_HATA_ARG;
    }

    int alinan = 0;
    int yeni_doluluk = 0;
    int cekisme = 0;

    pthread_mutex_lock(&k->ic_kilit);

    for (;;) {
        if (durdur != NULL && *durdur) {
            pthread_mutex_unlock(&k->ic_kilit);
            return DURUM_DURDURULDU;
        }

        int durum = ic_mantiksal_kilit_al(k, tid, ip_metrik, rag, durdur, &cekisme);
        if (durum != DURUM_TAMAM) {
            pthread_mutex_unlock(&k->ic_kilit);
            return durum;
        }

        if (kanal_doluluk_ic(k) > 0) {
            /* Kritik bölge: monotonik okuma imleci ile öğeyi çek ve sil */
            alinan = kanal_cek_ic(k);
            yeni_doluluk = kanal_doluluk_ic(k);

            if (k->metrik != NULL) {
                k->metrik->toplam_cikarma++;
            }

            /* Yer bekleyen üreticiyi işaretle; mantıksal kilidi log sonrası bırak */
            pthread_cond_signal(&k->dolu_degil_kosul);
            pthread_mutex_unlock(&k->ic_kilit);

            *deger_cikti = alinan;
            if (log != NULL) {
                log_olay(log, OLAY_KILIT_AL, "Is parcacigi %s, Kilit:%s kilidini aldi",
                         ip_ad, k->ad);
                log_olay(log, OLAY_TUKETIM,
                         "Is parcacigi %s <- %s tamponundan oge=%d tuketti (doluluk: %d/%d)",
                         ip_ad, k->ad, alinan, yeni_doluluk, k->kapasite);
                log_olay(log, OLAY_KILIT_BIRAK, "Is parcacigi %s, Kilit:%s kilidini birakti",
                         ip_ad, k->ad);
            }

            pthread_mutex_lock(&k->ic_kilit);
            ic_mantiksal_kilit_birak(k, tid, rag);
            pthread_mutex_unlock(&k->ic_kilit);
            return DURUM_TAMAM;
        }

        /*
         * Tampon boş: üreticilerin veri ekleyebilmesi için mantıksal kilidi
         * serbest bırakıp veri gelene kadar koşul değişkeninde bekliyoruz.
         */
        ic_mantiksal_kilit_birak(k, tid, rag);
        if (k->metrik != NULL) {
            k->metrik->bos_bloke_sayisi++;
        }
        rag_tampon_bekle(rag, tid, k->id, 0);

        uint64_t bek_bas = zaman_ns();
        while (kanal_doluluk_ic(k) <= 0) {
            if (durdur != NULL && *durdur) {
                metrik_bekleme_kaydet(ip_metrik, zaman_ns() - bek_bas, 0);
                rag_calisiyor(rag, tid);
                pthread_mutex_unlock(&k->ic_kilit);
                return DURUM_DURDURULDU;
            }
            struct timespec son_tarih = zaman_gercek_ts_ekle_ms(KOSUL_DILIM_MS);
            pthread_cond_timedwait(&k->bos_degil_kosul, &k->ic_kilit, &son_tarih);
        }
        metrik_bekleme_kaydet(ip_metrik, zaman_ns() - bek_bas, 0);
        rag_calisiyor(rag, tid);
    }
}

void kanal_tumunu_uyandir(ring_kanal_t *k) {
    if (k == NULL) {
        return;
    }
    pthread_mutex_lock(&k->ic_kilit);
    pthread_cond_broadcast(&k->kilit_kosul);
    pthread_cond_broadcast(&k->bos_degil_kosul);
    pthread_cond_broadcast(&k->dolu_degil_kosul);
    pthread_mutex_unlock(&k->ic_kilit);
}

void kanal_kilit_bekleyenleri_uyandir(ring_kanal_t *k) {
    if (k == NULL) {
        return;
    }
    pthread_mutex_lock(&k->ic_kilit);
    pthread_cond_broadcast(&k->kilit_kosul);
    pthread_mutex_unlock(&k->ic_kilit);
}

int kanal_anlik_doluluk(ring_kanal_t *k, int *kapasite_cikti) {
    if (k == NULL) {
        return 0;
    }
    pthread_mutex_lock(&k->ic_kilit);
    int adet = kanal_doluluk_ic(k);
    int kap = k->kapasite;
    pthread_mutex_unlock(&k->ic_kilit);

    if (kapasite_cikti != NULL) {
        *kapasite_cikti = kap;
    }
    return adet;
}
