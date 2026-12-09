/*
 * gozcu_rag.c — Çift Katmanlı RAG/WFG Kilitlenme Analizörü gerçekleştirimi.
 *
 * Kilit hiyerarşisi kuralı:
 *   graf_kilidi tutulurken HİÇBİR tampon kilidi alınmaz ve bloke edici
 *   hiçbir çağrı yapılmaz. Kurban uyandırma geri çağırımı (uyandir_cb)
 *   daima graf_kilidi bırakıldıktan sonra çağrılır.
 */

#define _XOPEN_SOURCE 700

#include "gozcu_rag.h"

#include <stdio.h>
#include <string.h>

/* 3-renkli DFS durumları */
#define RENK_BEYAZ 0
#define RENK_GRI   1
#define RENK_SIYAH 2

/* Döngü düğüm dizisinden dönüşten bağımsız FNV-1a kanonik imza üretir */
static uint64_t dongu_imzasi_hesapla(const int *dugumler, int uzunluk) {
    if (uzunluk <= 0) {
        return 0;
    }

    int en_kucuk_idx = 0;
    for (int i = 1; i < uzunluk; i++) {
        if (dugumler[i] < dugumler[en_kucuk_idx]) {
            en_kucuk_idx = i;
        }
    }

    uint64_t hash = 1469598103934665603ULL;
    for (int k = 0; k < uzunluk; k++) {
        int val = dugumler[(en_kucuk_idx + k) % uzunluk];
        hash ^= (uint64_t)(val + 17);
        hash *= 1099511628211ULL;
    }
    return hash;
}

/*
 * Yönlü komşuluk matrisi üzerinde 3-renkli DFS ile ilk döngüyü bulur.
 * Döngü düğümlerini `dongu_cikti` dizisine (döngü sırasıyla) yazar ve uzunluğunu döner.
 */
static int dfs_dongu_bul(int n, const uint8_t komsu[][MAKS_IS_PARCACIGI],
                         int *dongu_cikti, int maks_uzunluk) {
    uint8_t renk[MAKS_IS_PARCACIGI];
    int ebeveyn[MAKS_IS_PARCACIGI];
    int yigin_dugum[MAKS_IS_PARCACIGI];
    int yigin_sonraki[MAKS_IS_PARCACIGI];

    memset(renk, RENK_BEYAZ, (size_t)n);
    for (int i = 0; i < n; i++) {
        ebeveyn[i] = -1;
    }

    for (int bas = 0; bas < n; bas++) {
        if (renk[bas] != RENK_BEYAZ) {
            continue;
        }

        int tepe = 0;
        yigin_dugum[tepe] = bas;
        yigin_sonraki[tepe] = 0;
        renk[bas] = RENK_GRI;

        while (tepe >= 0) {
            int u = yigin_dugum[tepe];
            int v = yigin_sonraki[tepe];

            int ilerledi = 0;
            while (v < n) {
                yigin_sonraki[tepe] = v + 1;
                if (!komsu[u][v]) {
                    v++;
                    continue;
                }

                if (renk[v] == RENK_BEYAZ) {
                    ebeveyn[v] = u;
                    renk[v] = RENK_GRI;
                    tepe++;
                    yigin_dugum[tepe] = v;
                    yigin_sonraki[tepe] = 0;
                    ilerledi = 1;
                    break;
                } else if (renk[v] == RENK_GRI) {
                    /* Geri kenar (back-edge) yakalandı -> kesin döngüsel bekleme! */
                    int ters[MAKS_IS_PARCACIGI];
                    int adet = 0;
                    int cur = u;
                    ters[adet++] = cur;
                    while (cur != v && cur != -1 && adet < maks_uzunluk) {
                        cur = ebeveyn[cur];
                        if (cur != -1) {
                            ters[adet++] = cur;
                        }
                    }
                    /* v -> ... -> u sırasına çevir */
                    for (int k = 0; k < adet; k++) {
                        dongu_cikti[k] = ters[adet - 1 - k];
                    }
                    return adet;
                }
                v++;
            }

            if (!ilerledi) {
                renk[u] = RENK_SIYAH;
                tepe--;
            }
        }
    }

    return 0;
}

int gozcu_baslat(gozcu_rag_t *g, const yapilandirma_t *cfg,
                 izleyici_log_t *log, metrik_deposu_t *metrik,
                 int kurtarma_aktif, unsigned int tarama_ms,
                 const volatile sig_atomic_t *genel_durdur,
                 kaynak_uyandir_fn uyandir_cb,
                 tampon_doluluk_fn doluluk_cb,
                 void *cb_baglam) {
    if (g == NULL || cfg == NULL) {
        return DURUM_HATA_ARG;
    }

    memset(g, 0, sizeof(*g));
    if (pthread_mutex_init(&g->graf_kilidi, NULL) != 0) {
        return DURUM_HATA_SISTEM;
    }

    g->kaynak_sayisi = cfg->tampon_sayisi;
    for (int r = 0; r < g->kaynak_sayisi; r++) {
        snprintf(g->kaynak_ad[r], sizeof(g->kaynak_ad[r]), "%s", cfg->tamponlar[r].ad);
        g->kaynak_sahibi[r] = -1;
    }

    g->ip_sayisi = cfg->is_parcacigi_sayisi;
    for (int t = 0; t < g->ip_sayisi; t++) {
        snprintf(g->ip_ad[t], sizeof(g->ip_ad[t]), "%s", cfg->is_parcaciklari[t].ad);
        g->ip_durum[t] = IP_CALISIYOR;
        g->beklenen_kaynak[t] = -1;
        g->ip_giris_tampon[t] = cfg->is_parcaciklari[t].giris_tampon_id;
        g->ip_cikis_tampon[t] = cfg->is_parcaciklari[t].cikis_tampon_id;
    }

    g->tarama_araligi_ms = (tarama_ms > 0) ? tarama_ms : 20;
    g->bloke_uyari_esigi_ms = 500; /* 500 ms üzeri tekil bloke darboğaz uyarısı üretir */
    g->kurtarma_aktif = kurtarma_aktif;
    g->genel_durdur = genel_durdur;
    g->log = log;
    g->metrik = metrik;
    g->uyandir_cb = uyandir_cb;
    g->doluluk_cb = doluluk_cb;
    g->cb_baglam = cb_baglam;

    return DURUM_TAMAM;
}

void rag_kilit_bekle(gozcu_rag_t *g, int tid, int kaynak_id) {
    if (g == NULL || tid < 0 || tid >= g->ip_sayisi) {
        return;
    }
    pthread_mutex_lock(&g->graf_kilidi);
    g->ip_durum[tid] = IP_KILIT_BEKLIYOR;
    g->beklenen_kaynak[tid] = kaynak_id;
    g->bekleme_baslangic_ns[tid] = zaman_ns();
    if (kaynak_id >= 0 && kaynak_id < g->kaynak_sayisi) {
        g->kaynak_cekisme[kaynak_id]++;
    }
    pthread_mutex_unlock(&g->graf_kilidi);
}

void rag_kilit_alindi(gozcu_rag_t *g, int tid, int kaynak_id) {
    if (g == NULL || tid < 0 || tid >= g->ip_sayisi) {
        return;
    }
    pthread_mutex_lock(&g->graf_kilidi);
    if (kaynak_id >= 0 && kaynak_id < g->kaynak_sayisi) {
        g->kaynak_sahibi[kaynak_id] = tid;
    }
    g->ip_durum[tid] = IP_CALISIYOR;
    g->beklenen_kaynak[tid] = -1;
    g->bekleme_baslangic_ns[tid] = 0;
    pthread_mutex_unlock(&g->graf_kilidi);
}

void rag_kilit_birakildi(gozcu_rag_t *g, int tid, int kaynak_id) {
    if (g == NULL || kaynak_id < 0 || kaynak_id >= g->kaynak_sayisi) {
        return;
    }
    pthread_mutex_lock(&g->graf_kilidi);
    if (g->kaynak_sahibi[kaynak_id] == tid) {
        g->kaynak_sahibi[kaynak_id] = -1;
    }
    pthread_mutex_unlock(&g->graf_kilidi);
}

void rag_tampon_bekle(gozcu_rag_t *g, int tid, int kaynak_id, int dolu_mu) {
    if (g == NULL || tid < 0 || tid >= g->ip_sayisi) {
        return;
    }
    pthread_mutex_lock(&g->graf_kilidi);
    g->ip_durum[tid] = dolu_mu ? IP_TAMPON_DOLU_BEKLIYOR : IP_TAMPON_BOS_BEKLIYOR;
    g->beklenen_kaynak[tid] = kaynak_id;
    g->bekleme_baslangic_ns[tid] = zaman_ns();
    pthread_mutex_unlock(&g->graf_kilidi);
}

void rag_calisiyor(gozcu_rag_t *g, int tid) {
    if (g == NULL || tid < 0 || tid >= g->ip_sayisi) {
        return;
    }
    pthread_mutex_lock(&g->graf_kilidi);
    g->ip_durum[tid] = IP_CALISIYOR;
    g->beklenen_kaynak[tid] = -1;
    g->bekleme_baslangic_ns[tid] = 0;
    pthread_mutex_unlock(&g->graf_kilidi);
}

void rag_sonlandi(gozcu_rag_t *g, int tid) {
    if (g == NULL || tid < 0 || tid >= g->ip_sayisi) {
        return;
    }
    pthread_mutex_lock(&g->graf_kilidi);
    g->ip_durum[tid] = IP_SONLANDI;
    g->beklenen_kaynak[tid] = -1;
    g->bekleme_baslangic_ns[tid] = 0;
    for (int r = 0; r < g->kaynak_sayisi; r++) {
        if (g->kaynak_sahibi[r] == tid) {
            g->kaynak_sahibi[r] = -1;
        }
    }
    pthread_mutex_unlock(&g->graf_kilidi);
}

int rag_kurban_kontrol_ve_temizle(gozcu_rag_t *g, int tid) {
    if (g == NULL || tid < 0 || tid >= g->ip_sayisi) {
        return 0;
    }
    pthread_mutex_lock(&g->graf_kilidi);
    int kurban = g->kurban_istendi[tid];
    if (kurban) {
        g->kurban_istendi[tid] = 0;
    }
    pthread_mutex_unlock(&g->graf_kilidi);
    return kurban;
}

int gozcu_tek_tarama_yap(gozcu_rag_t *g) {
    if (g == NULL) {
        return 0;
    }

    int yeni_tespit = 0;
    uint64_t simdi = zaman_ns();

    /* 0. Tampon doluluk anlık görüntülerini graf_kilidi DIŞINDA örnekle */
    int doluluk_adet[MAKS_TAMPON] = {0};
    int doluluk_kap[MAKS_TAMPON] = {0};
    if (g->doluluk_cb != NULL) {
        for (int r = 0; r < g->kaynak_sayisi; r++) {
            int kap = 0;
            int adet = g->doluluk_cb(g->cb_baglam, r, &kap);
            doluluk_adet[r] = adet;
            doluluk_kap[r] = kap;
            if (g->metrik != NULL && kap > 0) {
                metrik_doluluk_ornekle(g->metrik, r, adet, kap);
            }
        }
    }

    /* Kurban uyandırma bilgisini kilit dışına taşımak için yerel tutucular */
    int uyandirilacak_kaynak = -1;
    char kilit_mesaj[360] = {0};
    char kurtarma_mesaj[256] = {0};
    char tampon_mesaj[360] = {0};
    char bloke_uyari_mesaj[256] = {0};

    pthread_mutex_lock(&g->graf_kilidi);

    /* =====================================================================
     * KATMAN 1: Kilit Düzeyi Bekleme Grafiği (WFG) — AB-BA / N-yönlü Döngü
     * ===================================================================== */
    uint8_t wfg[MAKS_IS_PARCACIGI][MAKS_IS_PARCACIGI];
    memset(wfg, 0, sizeof(wfg));

    for (int u = 0; u < g->ip_sayisi; u++) {
        if (g->ip_durum[u] == IP_KILIT_BEKLIYOR) {
            int r = g->beklenen_kaynak[u];
            if (r >= 0 && r < g->kaynak_sayisi) {
                int sahip = g->kaynak_sahibi[r];
                if (sahip >= 0 && sahip < g->ip_sayisi && sahip != u) {
                    wfg[u][sahip] = 1;
                }
            }
        }
    }

    int dongu[MAKS_IS_PARCACIGI];
    int dongu_uz = dfs_dongu_bul(g->ip_sayisi, wfg, dongu, MAKS_IS_PARCACIGI);

    if (dongu_uz >= 2) {
        uint64_t imza = dongu_imzasi_hesapla(dongu, dongu_uz);
        if (!g->aktif_kilit_dongusu || imza != g->son_kilit_dongu_imzasi) {
            g->aktif_kilit_dongusu = 1;
            g->son_kilit_dongu_imzasi = imza;
            yeni_tespit++;

            /* Okunaklı döngü zinciri oluştur: C1 --(Kilit:B)--> C3 --(Kilit:A)--> C1 */
            size_t poz = 0;
            poz += (size_t)snprintf(kilit_mesaj + poz, sizeof(kilit_mesaj) - poz,
                                    "Kilit Dongusel Bekleme (WFG): ");
            for (int k = 0; k < dongu_uz && poz < sizeof(kilit_mesaj) - 32; k++) {
                int u = dongu[k];
                int r = g->beklenen_kaynak[u];
                const char *r_ad = (r >= 0 && r < g->kaynak_sayisi) ? g->kaynak_ad[r] : "?";
                double bek_ms = (g->bekleme_baslangic_ns[u] > 0 && simdi >= g->bekleme_baslangic_ns[u])
                                    ? ns_to_ms(simdi - g->bekleme_baslangic_ns[u])
                                    : 0.0;
                poz += (size_t)snprintf(kilit_mesaj + poz, sizeof(kilit_mesaj) - poz,
                                        "%s(%.1fms) --[Kilit:%s]--> ",
                                        g->ip_ad[u], bek_ms, r_ad);
            }
            snprintf(kilit_mesaj + poz, sizeof(kilit_mesaj) - poz, "%s", g->ip_ad[dongu[0]]);

            /* Kurtarma etkinse dönen kurban seçimi ile bir iş parçacığını geri çek */
            if (g->kurtarma_aktif) {
                int kurban_idx = (int)(g->kurban_donus_sayaci % (unsigned int)dongu_uz);
                g->kurban_donus_sayaci++;
                int kurban_tid = dongu[kurban_idx];
                g->kurban_istendi[kurban_tid] = 1;
                uyandirilacak_kaynak = g->beklenen_kaynak[kurban_tid];

                const char *r_ad = (uyandirilacak_kaynak >= 0 && uyandirilacak_kaynak < g->kaynak_sayisi)
                                       ? g->kaynak_ad[uyandirilacak_kaynak]
                                       : "?";
                snprintf(kurtarma_mesaj, sizeof(kurtarma_mesaj),
                         "Kurban secildi: %s (Kilit:%s isteginden geri cekiliyor)",
                         g->ip_ad[kurban_tid], r_ad);
            }
        } else if (g->kurtarma_aktif) {
            /*
             * Aynı döngü hâlâ çözülmediyse kurban uyandırma sinyalini tazele
             * (yeni kilitlenme olarak çift sayma yapmadan).
             */
            int kurban_tid = dongu[0];
            g->kurban_istendi[kurban_tid] = 1;
            uyandirilacak_kaynak = g->beklenen_kaynak[kurban_tid];
        }
    } else {
        g->aktif_kilit_dongusu = 0;
        g->son_kilit_dongu_imzasi = 0;
    }

    /* =====================================================================
     * KATMAN 2: Tampon Düzeyi Döngüsel Bekleme (Kanal Doluluk Döngüsü)
     * ===================================================================== */
    if (g->kaynak_sayisi >= 2) {
        uint8_t kanal_graf[MAKS_IS_PARCACIGI][MAKS_IS_PARCACIGI];
        memset(kanal_graf, 0, sizeof(kanal_graf));

        for (int b = 0; b < g->kaynak_sayisi; b++) {
            int b_dolu = (doluluk_kap[b] > 0 && doluluk_adet[b] >= doluluk_kap[b]);
            if (!b_dolu) {
                continue;
            }

            /* Tampon b'yi boşaltabilecek tüm tüketicileri kontrol et */
            int tuketici_var = 0;
            int aktif_tuketici_var = 0;
            int hedef_maske[MAKS_TAMPON] = {0};

            for (int t = 0; t < g->ip_sayisi; t++) {
                if (g->ip_giris_tampon[t] != b || g->ip_durum[t] == IP_SONLANDI) {
                    continue;
                }
                tuketici_var = 1;
                if (g->ip_durum[t] == IP_TAMPON_DOLU_BEKLIYOR &&
                    g->beklenen_kaynak[t] >= 0 && g->beklenen_kaynak[t] < g->kaynak_sayisi) {
                    hedef_maske[g->beklenen_kaynak[t]] = 1;
                } else {
                    aktif_tuketici_var = 1;
                    break;
                }
            }

            if (tuketici_var && !aktif_tuketici_var) {
                for (int hedef = 0; hedef < g->kaynak_sayisi; hedef++) {
                    if (hedef_maske[hedef] && hedef != b) {
                        kanal_graf[b][hedef] = 1;
                    }
                }
            }
        }

        int tdongu[MAKS_IS_PARCACIGI];
        int tdongu_uz = dfs_dongu_bul(g->kaynak_sayisi, kanal_graf, tdongu, MAKS_TAMPON);
        if (tdongu_uz >= 2) {
            uint64_t timza = dongu_imzasi_hesapla(tdongu, tdongu_uz);
            if (!g->aktif_tampon_dongusu || timza != g->son_tampon_dongu_imzasi) {
                g->aktif_tampon_dongusu = 1;
                g->son_tampon_dongu_imzasi = timza;
                yeni_tespit++;

                size_t poz = 0;
                poz += (size_t)snprintf(tampon_mesaj + poz, sizeof(tampon_mesaj) - poz,
                                        "Tampon Duzeyi Dongusel Kilitlenme: ");
                for (int k = 0; k < tdongu_uz && poz < sizeof(tampon_mesaj) - 24; k++) {
                    poz += (size_t)snprintf(tampon_mesaj + poz, sizeof(tampon_mesaj) - poz,
                                            "%s[DOLU] -> ", g->kaynak_ad[tdongu[k]]);
                }
                snprintf(tampon_mesaj + poz, sizeof(tampon_mesaj) - poz,
                         "%s[DOLU]", g->kaynak_ad[tdongu[0]]);
            }
        } else {
            g->aktif_tampon_dongusu = 0;
            g->son_tampon_dongu_imzasi = 0;
        }
    }

    /* =====================================================================
     * KATMAN 3: Uzun Süreli Bloke / Darboğaz ve Kaynak Çekişmesi Tespiti
     * ===================================================================== */
    uint64_t esik_ns = (uint64_t)g->bloke_uyari_esigi_ms * 1000000ULL;
    uint64_t uyari_aralik_ns = 5000000000ULL; /* Aynı iş parçacığı için en fazla 5 sn'de bir uyar */
    for (int t = 0; t < g->ip_sayisi; t++) {
        if (g->ip_durum[t] == IP_CALISIYOR || g->ip_durum[t] == IP_SONLANDI) {
            continue;
        }
        if (g->bekleme_baslangic_ns[t] == 0 || simdi < g->bekleme_baslangic_ns[t]) {
            continue;
        }
        uint64_t gecen = simdi - g->bekleme_baslangic_ns[t];
        if (gecen >= esik_ns &&
            (g->son_uyari_ns[t] == 0 || simdi - g->son_uyari_ns[t] >= uyari_aralik_ns)) {
            g->son_uyari_ns[t] = simdi;
            int r = g->beklenen_kaynak[t];
            const char *r_ad = (r >= 0 && r < g->kaynak_sayisi) ? g->kaynak_ad[r] : "?";
            const char *sebep = (g->ip_durum[t] == IP_KILIT_BEKLIYOR) ? "Kilit Cekismesi"
                                : (g->ip_durum[t] == IP_TAMPON_DOLU_BEKLIYOR) ? "Tampon Dolu"
                                : "Tampon Bos (Darbogaz)";
            snprintf(bloke_uyari_mesaj, sizeof(bloke_uyari_mesaj),
                     "Is parcacigi %s %.1f ms'dir bloke (%s -> %s, cekisme=%lu)",
                     g->ip_ad[t], ns_to_ms(gecen), sebep, r_ad,
                     (r >= 0 && r < g->kaynak_sayisi) ? g->kaynak_cekisme[r] : 0UL);
            break; /* Tek taramada en fazla bir darboğaz uyarısı bas */
        }
    }

    pthread_mutex_unlock(&g->graf_kilidi);

    /* Tüm log, metrik ve uyandırma işlemleri graf_kilidi DIŞINDA gerçekleştirilir */
    if (kilit_mesaj[0] != '\0') {
        if (g->metrik != NULL) {
            metrik_kilitlenme_kaydet(g->metrik, 0);
        }
        if (g->log != NULL) {
            log_olay(g->log, OLAY_KILITLENME, "%s", kilit_mesaj);
        }
    }
    if (kurtarma_mesaj[0] != '\0') {
        if (g->metrik != NULL) {
            metrik_kurtarma_kaydet(g->metrik);
        }
        if (g->log != NULL) {
            log_olay(g->log, OLAY_KURTARMA, "%s", kurtarma_mesaj);
        }
    }
    if (uyandirilacak_kaynak >= 0 && g->uyandir_cb != NULL) {
        g->uyandir_cb(g->cb_baglam, uyandirilacak_kaynak);
    }
    if (tampon_mesaj[0] != '\0') {
        if (g->metrik != NULL) {
            metrik_kilitlenme_kaydet(g->metrik, 1);
        }
        if (g->log != NULL) {
            log_olay(g->log, OLAY_KILITLENME, "%s", tampon_mesaj);
        }
    }
    if (bloke_uyari_mesaj[0] != '\0') {
        if (g->metrik != NULL) {
            metrik_bloke_uyari_kaydet(g->metrik);
        }
        if (g->log != NULL) {
            log_olay(g->log, OLAY_BLOKE_UYARI, "%s", bloke_uyari_mesaj);
        }
    }

    return yeni_tespit;
}

static void *gozcu_dongu(void *arg) {
    gozcu_rag_t *g = (gozcu_rag_t *)arg;

    while (!g->gozcu_durdur && (g->genel_durdur == NULL || !(*g->genel_durdur))) {
        gozcu_tek_tarama_yap(g);
        guvenli_bekle_ms(g->tarama_araligi_ms, &g->gozcu_durdur);
    }

    return NULL;
}

int gozcu_izlemeyi_ac(gozcu_rag_t *g) {
    if (g == NULL) {
        return DURUM_HATA_ARG;
    }
    g->gozcu_durdur = 0;
    if (pthread_create(&g->gozcu_thread, NULL, gozcu_dongu, g) != 0) {
        return DURUM_HATA_SISTEM;
    }
    g->calisiyor = 1;
    return DURUM_TAMAM;
}

void gozcu_izlemeyi_kapat(gozcu_rag_t *g) {
    if (g == NULL || !g->calisiyor) {
        return;
    }
    g->gozcu_durdur = 1;
    pthread_join(g->gozcu_thread, NULL);
    g->calisiyor = 0;
}

void gozcu_yok_et(gozcu_rag_t *g) {
    if (g == NULL) {
        return;
    }
    gozcu_izlemeyi_kapat(g);
    pthread_mutex_destroy(&g->graf_kilidi);
}
