/*
 * metrik.c — Performans telemetrisi, rezervuar yüzdelik (p50/p95) hesabı,
 * CPU kullanımı (getrusage) ve CSV raporlama gerçekleştirimi.
 */

#define _XOPEN_SOURCE 700

#include "metrik.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int u64_karsilastir(const void *a, const void *b) {
    uint64_t va = *(const uint64_t *)a;
    uint64_t vb = *(const uint64_t *)b;
    if (va < vb) return -1;
    if (va > vb) return 1;
    return 0;
}

static double timeval_sn(struct timeval tv) {
    return (double)tv.tv_sec + (double)tv.tv_usec / 1000000.0;
}

void metrik_baslat(metrik_deposu_t *depo, int ip_sayisi, int tampon_sayisi) {
    if (depo == NULL) {
        return;
    }

    memset(depo, 0, sizeof(*depo));
    pthread_mutex_init(&depo->genel_kilit, NULL);
    depo->ip_sayisi = ip_sayisi;
    depo->tampon_sayisi = tampon_sayisi;

    for (int i = 0; i < ip_sayisi; i++) {
        depo->ip[i].ornek_tohum = (uint32_t)(0x9E3779B9U ^ (uint32_t)(i + 1) * 2654435761U);
    }

    depo->baslangic_ns = zaman_ns();
    getrusage(RUSAGE_SELF, &depo->cpu_baslangic);
}

void metrik_bitir(metrik_deposu_t *depo) {
    if (depo == NULL) {
        return;
    }
    depo->bitis_ns = zaman_ns();
    getrusage(RUSAGE_SELF, &depo->cpu_bitis);
}

void metrik_yok_et(metrik_deposu_t *depo) {
    if (depo == NULL) {
        return;
    }
    pthread_mutex_destroy(&depo->genel_kilit);
}

void metrik_bekleme_kaydet(ip_metrik_t *m, uint64_t bekleme_ns, int kilit_mi) {
    if (m == NULL) {
        return;
    }

    if (kilit_mi) {
        m->kilit_bekleme_sayisi++;
        m->kilit_bekleme_toplam_ns += bekleme_ns;
    } else {
        m->tampon_bekleme_sayisi++;
        m->tampon_bekleme_toplam_ns += bekleme_ns;
    }

    if (bekleme_ns > m->en_uzun_bloke_ns) {
        m->en_uzun_bloke_ns = bekleme_ns;
    }

    /*
     * Algorithm R (Vitter rezervuar örneklemesi):
     * 60 saniyelik deney boyunca sabit bellekte tüm bekleme olaylarını
     * istatistiksel olarak yansız biçimde örnekler (p50/p95 hesabı için).
     */
    m->toplam_ornek_gorulen++;
    if (m->ornek_adet < METRIK_ORNEK_KAPASITE) {
        m->bekleme_ornekleri[m->ornek_adet++] = bekleme_ns;
    } else {
        unsigned long j = (unsigned long)(hizli_rastgele(&m->ornek_tohum) % m->toplam_ornek_gorulen);
        if (j < METRIK_ORNEK_KAPASITE) {
            m->bekleme_ornekleri[j] = bekleme_ns;
        }
    }
}

void metrik_doluluk_ornekle(metrik_deposu_t *depo, int tampon_id, int anlik_adet, int kapasite) {
    if (depo == NULL || tampon_id < 0 || tampon_id >= depo->tampon_sayisi || kapasite <= 0) {
        return;
    }
    pthread_mutex_lock(&depo->genel_kilit);
    depo->tampon[tampon_id].doluluk_orani_toplam += (double)anlik_adet / (double)kapasite;
    depo->tampon[tampon_id].doluluk_ornek_sayisi++;
    pthread_mutex_unlock(&depo->genel_kilit);
}

void metrik_kilitlenme_kaydet(metrik_deposu_t *depo, int tampon_duzeyi_mi) {
    if (depo == NULL) {
        return;
    }
    pthread_mutex_lock(&depo->genel_kilit);
    if (tampon_duzeyi_mi) {
        depo->tampon_kilitlenmesi_sayisi++;
    } else {
        depo->kilit_kilitlenmesi_sayisi++;
    }
    pthread_mutex_unlock(&depo->genel_kilit);
}

void metrik_kurtarma_kaydet(metrik_deposu_t *depo) {
    if (depo == NULL) {
        return;
    }
    pthread_mutex_lock(&depo->genel_kilit);
    depo->toplam_kurtarma_sayisi++;
    pthread_mutex_unlock(&depo->genel_kilit);
}

void metrik_bloke_uyari_kaydet(metrik_deposu_t *depo) {
    if (depo == NULL) {
        return;
    }
    pthread_mutex_lock(&depo->genel_kilit);
    depo->bloke_uyari_sayisi++;
    pthread_mutex_unlock(&depo->genel_kilit);
}

typedef struct {
    double        gecen_sn;
    unsigned long toplam_uretim;
    unsigned long toplam_tuketim;
    double        uretim_verim;
    double        tuketim_verim;
    double        ort_bekleme_ms;
    double        p50_bekleme_ms;
    double        p95_bekleme_ms;
    double        maks_bloke_ms;
    double        ort_ip_bloke_sn;
    double        toplam_bloke_sn;
    double        bloke_orani_yuzde;
    double        kilit_bekleme_ort_ms;
    double        tampon_bekleme_ort_ms;
    double        cekisme_orani_yuzde;
    double        ort_tampon_doluluk_yuzde;
    double        cpu_yuzde;
    double        cpu_user_sn;
    double        cpu_sys_sn;
    unsigned long toplam_kilitlenme;
    double        kilitlenme_sikligi_sn;
    double        kilitlenme_sikligi_dk;
} ozet_hesap_t;

static void ozet_hesapla(const metrik_deposu_t *depo, ozet_hesap_t *oz) {
    memset(oz, 0, sizeof(*oz));

    uint64_t sure_ns = (depo->bitis_ns > depo->baslangic_ns)
                           ? (depo->bitis_ns - depo->baslangic_ns)
                           : 1ULL;
    oz->gecen_sn = ns_to_sn(sure_ns);

    unsigned long toplam_kilit_bek_say = 0;
    uint64_t toplam_kilit_bek_ns = 0;
    unsigned long toplam_tampon_bek_say = 0;
    uint64_t toplam_tampon_bek_ns = 0;
    int tum_ornek_kap = depo->ip_sayisi * METRIK_ORNEK_KAPASITE;
    uint64_t *birlesik_ornek = NULL;
    int birlesik_adet = 0;

    if (tum_ornek_kap > 0) {
        birlesik_ornek = (uint64_t *)malloc((size_t)tum_ornek_kap * sizeof(uint64_t));
    }

    for (int i = 0; i < depo->ip_sayisi; i++) {
        const ip_metrik_t *m = &depo->ip[i];
        oz->toplam_uretim += m->uretilen_oge;
        oz->toplam_tuketim += m->tuketilen_oge;
        toplam_kilit_bek_say += m->kilit_bekleme_sayisi;
        toplam_kilit_bek_ns += m->kilit_bekleme_toplam_ns;
        toplam_tampon_bek_say += m->tampon_bekleme_sayisi;
        toplam_tampon_bek_ns += m->tampon_bekleme_toplam_ns;

        double maks_ms = ns_to_ms(m->en_uzun_bloke_ns);
        if (maks_ms > oz->maks_bloke_ms) {
            oz->maks_bloke_ms = maks_ms;
        }

        if (birlesik_ornek != NULL) {
            for (int j = 0; j < m->ornek_adet; j++) {
                birlesik_ornek[birlesik_adet++] = m->bekleme_ornekleri[j];
            }
        }
    }

    oz->uretim_verim = (double)oz->toplam_uretim / oz->gecen_sn;
    oz->tuketim_verim = (double)oz->toplam_tuketim / oz->gecen_sn;

    unsigned long toplam_bek_olay = toplam_kilit_bek_say + toplam_tampon_bek_say;
    uint64_t toplam_bek_ns = toplam_kilit_bek_ns + toplam_tampon_bek_ns;

    if (toplam_bek_olay > 0) {
        oz->ort_bekleme_ms = ns_to_ms(toplam_bek_ns) / (double)toplam_bek_olay;
    }
    if (toplam_kilit_bek_say > 0) {
        oz->kilit_bekleme_ort_ms = ns_to_ms(toplam_kilit_bek_ns) / (double)toplam_kilit_bek_say;
    }
    if (toplam_tampon_bek_say > 0) {
        oz->tampon_bekleme_ort_ms = ns_to_ms(toplam_tampon_bek_ns) / (double)toplam_tampon_bek_say;
    }

    if (birlesik_ornek != NULL && birlesik_adet > 0) {
        qsort(birlesik_ornek, (size_t)birlesik_adet, sizeof(uint64_t), u64_karsilastir);
        int idx50 = (int)((double)(birlesik_adet - 1) * 0.50);
        int idx95 = (int)((double)(birlesik_adet - 1) * 0.95);
        oz->p50_bekleme_ms = ns_to_ms(birlesik_ornek[idx50]);
        oz->p95_bekleme_ms = ns_to_ms(birlesik_ornek[idx95]);
    }
    free(birlesik_ornek);

    oz->toplam_bloke_sn = ns_to_sn(toplam_bek_ns);
    if (depo->ip_sayisi > 0) {
        oz->ort_ip_bloke_sn = oz->toplam_bloke_sn / (double)depo->ip_sayisi;
        double toplam_ip_zamani = oz->gecen_sn * (double)depo->ip_sayisi;
        if (toplam_ip_zamani > 0.0) {
            oz->bloke_orani_yuzde = (oz->toplam_bloke_sn / toplam_ip_zamani) * 100.0;
            if (oz->bloke_orani_yuzde > 100.0) {
                oz->bloke_orani_yuzde = 100.0;
            }
        }
    }

    unsigned long top_kilit_istek = 0;
    unsigned long top_cekisme = 0;
    double doluluk_toplam = 0.0;
    int doluluk_gecerli = 0;
    for (int b = 0; b < depo->tampon_sayisi; b++) {
        top_kilit_istek += depo->tampon[b].toplam_kilit_istegi;
        top_cekisme += depo->tampon[b].cekismeli_kilit_alma;
        if (depo->tampon[b].doluluk_ornek_sayisi > 0) {
            doluluk_toplam += (depo->tampon[b].doluluk_orani_toplam /
                               (double)depo->tampon[b].doluluk_ornek_sayisi) * 100.0;
            doluluk_gecerli++;
        }
    }
    if (top_kilit_istek > 0) {
        oz->cekisme_orani_yuzde = ((double)top_cekisme / (double)top_kilit_istek) * 100.0;
    }
    if (doluluk_gecerli > 0) {
        oz->ort_tampon_doluluk_yuzde = doluluk_toplam / (double)doluluk_gecerli;
    }

    oz->cpu_user_sn = timeval_sn(depo->cpu_bitis.ru_utime) - timeval_sn(depo->cpu_baslangic.ru_utime);
    oz->cpu_sys_sn = timeval_sn(depo->cpu_bitis.ru_stime) - timeval_sn(depo->cpu_baslangic.ru_stime);
    if (oz->cpu_user_sn < 0.0) oz->cpu_user_sn = 0.0;
    if (oz->cpu_sys_sn < 0.0) oz->cpu_sys_sn = 0.0;
    oz->cpu_yuzde = ((oz->cpu_user_sn + oz->cpu_sys_sn) / oz->gecen_sn) * 100.0;

    oz->toplam_kilitlenme = depo->kilit_kilitlenmesi_sayisi + depo->tampon_kilitlenmesi_sayisi;
    oz->kilitlenme_sikligi_sn = (double)oz->toplam_kilitlenme / oz->gecen_sn;
    oz->kilitlenme_sikligi_dk = oz->kilitlenme_sikligi_sn * 60.0;
}

void metrik_rapor_yazdir(const metrik_deposu_t *depo, const yapilandirma_t *cfg,
                         const char *etiket) {
    if (depo == NULL || cfg == NULL) {
        return;
    }

    ozet_hesap_t oz;
    ozet_hesapla(depo, &oz);

    printf("\n======================================================================\n");
    printf("  PERFORMANS VE KILITLENME ANALIZ RAPORU%s%s\n",
           (etiket != NULL && etiket[0] != '\0') ? " — " : "",
           (etiket != NULL) ? etiket : "");
    printf("======================================================================\n");
    printf("  Gercek Calisma Suresi       : %.3f sn\n", oz.gecen_sn);
    printf("  Toplam Uretim / Tuketim     : %lu / %lu oge\n",
           oz.toplam_uretim, oz.toplam_tuketim);
    printf("  Verim (Throughput)          : %.2f uretim/sn | %.2f tuketim/sn\n",
           oz.uretim_verim, oz.tuketim_verim);
    printf("  Ortalama Bekleme Suresi     : %.3f ms (Medyan p50: %.3f ms, p95: %.3f ms)\n",
           oz.ort_bekleme_ms, oz.p50_bekleme_ms, oz.p95_bekleme_ms);
    printf("    -> Kilit Bekleme Ort.     : %.3f ms\n", oz.kilit_bekleme_ort_ms);
    printf("    -> Tampon Bekleme Ort.    : %.3f ms\n", oz.tampon_bekleme_ort_ms);
    printf("  En Uzun Tekil Bloke Suresi  : %.3f ms\n", oz.maks_bloke_ms);
    printf("  Is Parcacigi Bloke Suresi   : Ort %.3f sn/ip | Toplam %.3f sn (%%%.2f)\n",
           oz.ort_ip_bloke_sn, oz.toplam_bloke_sn, oz.bloke_orani_yuzde);
    printf("  Kilit Cekisme Orani         : %%%.2f\n", oz.cekisme_orani_yuzde);
    printf("  Ortalama Tampon Dolulugu    : %%%.2f\n", oz.ort_tampon_doluluk_yuzde);
    printf("  CPU Kullanimi (getrusage)   : %%%.2f (User: %.3f sn, Sys: %.3f sn)\n",
           oz.cpu_yuzde, oz.cpu_user_sn, oz.cpu_sys_sn);
    printf("  Kilitlenme (Deadlock)       : %lu toplam (Kilit: %lu, Tampon: %lu)\n",
           oz.toplam_kilitlenme,
           depo->kilit_kilitlenmesi_sayisi,
           depo->tampon_kilitlenmesi_sayisi);
    printf("  Kilitlenme Sikligi          : %.4f /sn (%.2f /dk) | Kurtarma: %lu\n",
           oz.kilitlenme_sikligi_sn, oz.kilitlenme_sikligi_dk, depo->toplam_kurtarma_sayisi);
    printf("  Uzun Bloke/Darbogaz Uyarisi : %lu\n", depo->bloke_uyari_sayisi);

    printf("\n  --- Tampon Bazli Istatistikler ---\n");
    printf("  %-6s %-6s %-9s %-9s %-9s %-9s %-10s %-9s\n",
           "Tampon", "Kap.", "Ekleme", "Cikarma", "DoluBlk", "BosBlk", "Cekisme%", "OrtDolu%");
    for (int b = 0; b < cfg->tampon_sayisi; b++) {
        const tampon_metrik_t *tm = &depo->tampon[b];
        double cek_yuzde = (tm->toplam_kilit_istegi > 0)
                               ? ((double)tm->cekismeli_kilit_alma / (double)tm->toplam_kilit_istegi) * 100.0
                               : 0.0;
        double ort_dolu = (tm->doluluk_ornek_sayisi > 0)
                              ? (tm->doluluk_orani_toplam / (double)tm->doluluk_ornek_sayisi) * 100.0
                              : 0.0;
        printf("  %-6s %-6d %-9lu %-9lu %-9lu %-9lu %8.2f%% %8.2f%%\n",
               cfg->tamponlar[b].ad, cfg->tamponlar[b].kapasite,
               tm->toplam_ekleme, tm->toplam_cikarma,
               tm->dolu_bloke_sayisi, tm->bos_bloke_sayisi,
               cek_yuzde, ort_dolu);
    }

    printf("\n  --- Is Parcacigi Bazli Ozet ---\n");
    printf("  %-7s %-12s %-8s %-8s %-11s %-11s %-7s\n",
           "Kimlik", "Rol", "Uretim", "Tuketim", "Bloke(sn)", "OrtBek(ms)", "Kurban");
    for (int i = 0; i < cfg->is_parcacigi_sayisi; i++) {
        const is_parcacigi_tanimi_t *t = &cfg->is_parcaciklari[i];
        const ip_metrik_t *m = &depo->ip[i];
        const char *rol_str = (t->rol == ROL_URETICI) ? "Uretici"
                              : (t->rol == ROL_TUKETICI) ? "Tuketici" : "AraIsleyici";
        uint64_t ip_bloke_ns = m->kilit_bekleme_toplam_ns + m->tampon_bekleme_toplam_ns;
        unsigned long ip_bek_say = m->kilit_bekleme_sayisi + m->tampon_bekleme_sayisi;
        double ip_ort_ms = (ip_bek_say > 0) ? (ns_to_ms(ip_bloke_ns) / (double)ip_bek_say) : 0.0;
        printf("  %-7s %-12s %-8lu %-8lu %10.3f %10.3f %6lu\n",
               t->ad, rol_str, m->uretilen_oge, m->tuketilen_oge,
               ns_to_sn(ip_bloke_ns), ip_ort_ms, m->kurban_geri_cekilme);
    }
    printf("======================================================================\n\n");
}

int metrik_csv_ekle(const metrik_deposu_t *depo, const yapilandirma_t *cfg,
                    const char *csv_yolu, const char *etiket) {
    if (depo == NULL || cfg == NULL || csv_yolu == NULL || csv_yolu[0] == '\0') {
        return DURUM_HATA_ARG;
    }

    int baslik_gerekli = 0;
    FILE *kontrol = fopen(csv_yolu, "r");
    if (kontrol == NULL) {
        baslik_gerekli = 1;
    } else {
        fseek(kontrol, 0, SEEK_END);
        if (ftell(kontrol) == 0) {
            baslik_gerekli = 1;
        }
        fclose(kontrol);
    }

    FILE *fp = fopen(csv_yolu, "a");
    if (fp == NULL) {
        return DURUM_HATA_DOSYA;
    }

    if (baslik_gerekli) {
        fprintf(fp,
                "etiket,sure_sn,ip_sayisi,tampon_sayisi,toplam_uretim,toplam_tuketim,"
                "uretim_verim_sn,tuketim_verim_sn,ort_bekleme_ms,p50_bekleme_ms,"
                "p95_bekleme_ms,maks_bloke_ms,ort_ip_bloke_sn,bloke_orani_yuzde,"
                "kilit_bekleme_ort_ms,tampon_bekleme_ort_ms,cekisme_orani_yuzde,"
                "ort_tampon_doluluk_yuzde,cpu_yuzde,kilitlenme_toplam,kilitlenme_kilit,"
                "kilitlenme_tampon,kilitlenme_sikligi_sn,kurtarma_sayisi,bloke_uyari\n");
    }

    ozet_hesap_t oz;
    ozet_hesapla(depo, &oz);

    fprintf(fp,
            "\"%s\",%.3f,%d,%d,%lu,%lu,%.3f,%.3f,%.4f,%.4f,%.4f,%.4f,%.4f,%.3f,"
            "%.4f,%.4f,%.3f,%.3f,%.3f,%lu,%lu,%lu,%.5f,%lu,%lu\n",
            (etiket != NULL && etiket[0] != '\0') ? etiket : "Deney",
            oz.gecen_sn,
            cfg->is_parcacigi_sayisi,
            cfg->tampon_sayisi,
            oz.toplam_uretim,
            oz.toplam_tuketim,
            oz.uretim_verim,
            oz.tuketim_verim,
            oz.ort_bekleme_ms,
            oz.p50_bekleme_ms,
            oz.p95_bekleme_ms,
            oz.maks_bloke_ms,
            oz.ort_ip_bloke_sn,
            oz.bloke_orani_yuzde,
            oz.kilit_bekleme_ort_ms,
            oz.tampon_bekleme_ort_ms,
            oz.cekisme_orani_yuzde,
            oz.ort_tampon_doluluk_yuzde,
            oz.cpu_yuzde,
            oz.toplam_kilitlenme,
            depo->kilit_kilitlenmesi_sayisi,
            depo->tampon_kilitlenmesi_sayisi,
            oz.kilitlenme_sikligi_sn,
            depo->toplam_kurtarma_sayisi,
            depo->bloke_uyari_sayisi);

    fclose(fp);
    return DURUM_TAMAM;
}
