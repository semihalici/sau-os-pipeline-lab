/*
 * main.c — Çoklu İş Parçacıklı Üretici-Tüketici, Kilitlenme Analizi ve
 * Performans Ölçüm Sistemi (Ana Orkestrasyon Modülü).
 *
 * Sakarya Üniversitesi Bilgisayar Mühendisliği — İşletim Sistemleri Projesi
 */

#define _XOPEN_SOURCE 700

#include "common/utils.h"
#include "consumer.h"
#include "gozcu_rag.h"
#include "izleyici_log.h"
#include "metrik.h"
#include "parser.h"
#include "producer.h"
#include "ring_kanal.h"

#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Sinyal yakalayıcı ve süre bitimi için ortak atomik durdurma bayrağı */
static volatile sig_atomic_t g_durdur = 0;

static void sinyal_yakala(int sig) {
    (void)sig;
    g_durdur = 1;
}

typedef struct {
    ring_kanal_t *kanallar;
    int           kanal_sayisi;
} kanal_dizisi_baglam_t;

/* Gözcü geri çağırımı: kurban seçilen iş parçacığının beklediği kilidi uyandırır */
static void kanal_uyandir_cb(void *baglam, int kaynak_id) {
    kanal_dizisi_baglam_t *kd = (kanal_dizisi_baglam_t *)baglam;
    if (kd == NULL || kaynak_id < 0 || kaynak_id >= kd->kanal_sayisi) {
        return;
    }
    kanal_kilit_bekleyenleri_uyandir(&kd->kanallar[kaynak_id]);
}

/* Gözcü geri çağırımı: tampon doluluk anlık görüntüsünü güvenli okur */
static int kanal_doluluk_cb(void *baglam, int kaynak_id, int *kapasite_cikti) {
    kanal_dizisi_baglam_t *kd = (kanal_dizisi_baglam_t *)baglam;
    if (kd == NULL || kaynak_id < 0 || kaynak_id >= kd->kanal_sayisi) {
        if (kapasite_cikti != NULL) *kapasite_cikti = 0;
        return 0;
    }
    return kanal_anlik_doluluk(&kd->kanallar[kaynak_id], kapasite_cikti);
}

static void kullanim_yazdir(const char *program_adi) {
    printf("Kullanim: %s <yapilandirma_dosyasi> [secenekler]\n\n", program_adi);
    printf("Secenekler:\n");
    printf("  -k, --kilitlenme-modu   Yapay kilitlenme (zit kilit sirasi) modunu ac\n");
    printf("  -r, --kurtarma=0|1      Kilitlenme tespitinde kurban geri cekilmesi (varsayilan: 1)\n");
    printf("  -l, --log=DOSYA         Ayrintili olay gunlugunu dosyaya kaydet\n");
    printf("  -v, --detayli           Tum uretim/tuketim/kilit olaylarini terminale yaz\n");
    printf("  -q, --sessiz            Terminalde yalnizca kilitlenme ve sonuc ozeti goster\n");
    printf("  -c, --csv=DOSYA         Performans ozetini CSV dosyasina ekle\n");
    printf("  -e, --etiket=AD         Rapor ve CSV icin deney etiketi belirle\n");
    printf("  -t, --sure=SN           Yapilandirmadaki t degerini (sn) gecersiz kil\n");
    printf("  -h, --yardim            Bu yardim metnini goster\n");
}

int main(int argc, char *argv[]) {
    if (argc < 2) {
        kullanim_yazdir(argv[0]);
        return EXIT_FAILURE;
    }

    const char *cfg_yolu = NULL;
    const char *log_yolu = NULL;
    const char *csv_yolu = NULL;
    const char *etiket = "";
    int zorla_kilitlenme = 0;
    int kurtarma_aktif = 1;
    int sure_gecersiz_kil = 0;
    log_seviyesi_t log_seviyesi = LOG_OZET;

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "-h") == 0 || strcmp(argv[i], "--yardim") == 0) {
            kullanim_yazdir(argv[0]);
            return EXIT_SUCCESS;
        } else if (strcmp(argv[i], "-k") == 0 || strcmp(argv[i], "--kilitlenme-modu") == 0) {
            zorla_kilitlenme = 1;
        } else if (strcmp(argv[i], "-v") == 0 || strcmp(argv[i], "--detayli") == 0) {
            log_seviyesi = LOG_DETAYLI;
        } else if (strcmp(argv[i], "-q") == 0 || strcmp(argv[i], "--sessiz") == 0) {
            log_seviyesi = LOG_SESSIZ;
        } else if (strncmp(argv[i], "--kurtarma=", 11) == 0) {
            kurtarma_aktif = (atoi(argv[i] + 11) != 0);
        } else if (strcmp(argv[i], "-r") == 0 && i + 1 < argc) {
            kurtarma_aktif = (atoi(argv[++i]) != 0);
        } else if (strncmp(argv[i], "--log=", 6) == 0) {
            log_yolu = argv[i] + 6;
        } else if (strcmp(argv[i], "-l") == 0 && i + 1 < argc) {
            log_yolu = argv[++i];
        } else if (strncmp(argv[i], "--csv=", 6) == 0) {
            csv_yolu = argv[i] + 6;
        } else if (strcmp(argv[i], "-c") == 0 && i + 1 < argc) {
            csv_yolu = argv[++i];
        } else if (strncmp(argv[i], "--etiket=", 9) == 0) {
            etiket = argv[i] + 9;
        } else if (strcmp(argv[i], "-e") == 0 && i + 1 < argc) {
            etiket = argv[++i];
        } else if (strncmp(argv[i], "--sure=", 7) == 0) {
            if (tam_sayi_oku(argv[i] + 7, &sure_gecersiz_kil) != 0 || sure_gecersiz_kil <= 0) {
                fprintf(stderr, "Hata: gecersiz --sure degeri.\n");
                return EXIT_FAILURE;
            }
        } else if (strcmp(argv[i], "-t") == 0 && i + 1 < argc) {
            if (tam_sayi_oku(argv[++i], &sure_gecersiz_kil) != 0 || sure_gecersiz_kil <= 0) {
                fprintf(stderr, "Hata: gecersiz -t degeri.\n");
                return EXIT_FAILURE;
            }
        } else if (argv[i][0] != '-' && cfg_yolu == NULL) {
            cfg_yolu = argv[i];
        } else {
            fprintf(stderr, "Bilinmeyen secenek: %s\n", argv[i]);
            kullanim_yazdir(argv[0]);
            return EXIT_FAILURE;
        }
    }

    if (cfg_yolu == NULL) {
        fprintf(stderr, "Hata: bir yapilandirma dosyasi belirtmelisiniz.\n");
        kullanim_yazdir(argv[0]);
        return EXIT_FAILURE;
    }

    /* 1. Yapılandırmayı oku ve doğrula */
    yapilandirma_t cfg;
    if (yapilandirma_yukle(cfg_yolu, &cfg) != DURUM_TAMAM) {
        return EXIT_FAILURE;
    }
    if (zorla_kilitlenme) {
        cfg.kilitlenme_modu = 1;
    }
    if (sure_gecersiz_kil > 0) {
        cfg.calisma_suresi_sn = sure_gecersiz_kil;
    }

    yapilandirma_yazdir(&cfg);

    /* SIGINT / SIGTERM gelirse temiz kapanış için işleyici bağla */
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = sinyal_yakala;
    sigemptyset(&sa.sa_mask);
    sigaction(SIGINT, &sa, NULL);
    sigaction(SIGTERM, &sa, NULL);

    /* 2. Telemetri ve olay günlüğü alt sistemlerini başlat */
    metrik_deposu_t metrik;
    metrik_baslat(&metrik, cfg.is_parcacigi_sayisi, cfg.tampon_sayisi);

    izleyici_log_t log;
    if (log_baslat(&log, log_yolu, log_seviyesi, metrik.baslangic_ns) != DURUM_TAMAM) {
        fprintf(stderr, "Hata: log dosyasi acilamadi: %s\n",
                (log_yolu != NULL) ? log_yolu : "(yok)");
        metrik_yok_et(&metrik);
        return EXIT_FAILURE;
    }

    /* 3. Paylaşılan sınırlı tamponları oluştur */
    ring_kanal_t kanallar[MAKS_TAMPON];
    int olusturulan_kanal = 0;
    for (int b = 0; b < cfg.tampon_sayisi; b++) {
        if (kanal_olustur(&kanallar[b], b, cfg.tamponlar[b].ad,
                          cfg.tamponlar[b].kapasite, &metrik.tampon[b]) != DURUM_TAMAM) {
            fprintf(stderr, "Hata: '%s' tamponu olusturulamadi.\n", cfg.tamponlar[b].ad);
            for (int k = 0; k < olusturulan_kanal; k++) {
                kanal_yok_et(&kanallar[k]);
            }
            log_kapat(&log);
            metrik_yok_et(&metrik);
            return EXIT_FAILURE;
        }
        olusturulan_kanal++;
    }

    /* 4. Çift Katmanlı RAG/WFG Kilitlenme Gözcüsünü başlat */
    kanal_dizisi_baglam_t kd_baglam = { kanallar, cfg.tampon_sayisi };
    gozcu_rag_t rag;
    if (gozcu_baslat(&rag, &cfg, &log, &metrik, kurtarma_aktif, 20, &g_durdur,
                     kanal_uyandir_cb, kanal_doluluk_cb, &kd_baglam) != DURUM_TAMAM) {
        fprintf(stderr, "Hata: kilitlenme gozcusu baslatilamadi.\n");
        for (int k = 0; k < olusturulan_kanal; k++) kanal_yok_et(&kanallar[k]);
        log_kapat(&log);
        metrik_yok_et(&metrik);
        return EXIT_FAILURE;
    }

    log_olay(&log, OLAY_SISTEM,
             "Simulasyon baslatildi (sure=%dsn, mod=%s, kurtarma=%s, dosya=%s)",
             cfg.calisma_suresi_sn,
             cfg.kilitlenme_modu ? "kilitlenme" : "normal",
             kurtarma_aktif ? "acik" : "kapali",
             cfg_yolu);

    if (gozcu_izlemeyi_ac(&rag) != DURUM_TAMAM) {
        fprintf(stderr, "Hata: gozcu is parcacigi olusturulamadi.\n");
        gozcu_yok_et(&rag);
        for (int k = 0; k < olusturulan_kanal; k++) kanal_yok_et(&kanallar[k]);
        log_kapat(&log);
        metrik_yok_et(&metrik);
        return EXIT_FAILURE;
    }

    /* 5. Üretici ve tüketici/ara-işleyici iş parçacıklarını başlat */
    pthread_t         threadler[MAKS_IS_PARCACIGI];
    int               baslatilan[MAKS_IS_PARCACIGI];
    uretici_baglami_t uretici_baglamlar[MAKS_IS_PARCACIGI];
    tuketici_baglami_t tuketici_baglamlar[MAKS_IS_PARCACIGI];
    memset(baslatilan, 0, sizeof(baslatilan));

    for (int i = 0; i < cfg.is_parcacigi_sayisi; i++) {
        const is_parcacigi_tanimi_t *ip = &cfg.is_parcaciklari[i];
        int rc = 0;

        if (ip->rol == ROL_URETICI) {
            uretici_baglamlar[i].tanim = ip;
            uretici_baglamlar[i].hedef_kanal = &kanallar[ip->cikis_tampon_id];
            uretici_baglamlar[i].metrik = &metrik.ip[i];
            uretici_baglamlar[i].rag = &rag;
            uretici_baglamlar[i].log = &log;
            uretici_baglamlar[i].durdur_bayragi = &g_durdur;
            rc = pthread_create(&threadler[i], NULL, uretici_calistir, &uretici_baglamlar[i]);
        } else {
            tuketici_baglamlar[i].tanim = ip;
            tuketici_baglamlar[i].giris_kanal = &kanallar[ip->giris_tampon_id];
            tuketici_baglamlar[i].cikis_kanal =
                (ip->cikis_tampon_id >= 0) ? &kanallar[ip->cikis_tampon_id] : NULL;
            tuketici_baglamlar[i].kilitlenme_modu = cfg.kilitlenme_modu;
            tuketici_baglamlar[i].metrik = &metrik.ip[i];
            tuketici_baglamlar[i].rag = &rag;
            tuketici_baglamlar[i].log = &log;
            tuketici_baglamlar[i].durdur_bayragi = &g_durdur;
            rc = pthread_create(&threadler[i], NULL, tuketici_calistir, &tuketici_baglamlar[i]);
        }

        if (rc != 0) {
            fprintf(stderr, "Hata: '%s' is parcacigi olusturulamadi (kod=%d).\n", ip->ad, rc);
            g_durdur = 1;
            break;
        }
        baslatilan[i] = 1;
    }

    /* 6. Yapılandırılan t saniye boyunca çalıştır ve ara durum bildir */
    uint64_t hedef_bitis_ns = metrik.baslangic_ns +
                              (uint64_t)cfg.calisma_suresi_sn * 1000000000ULL;
    int sonraki_nabiz_sn = 15;

    while (!g_durdur) {
        uint64_t simdi = zaman_ns();
        if (simdi >= hedef_bitis_ns) {
            break;
        }

        int gecen_sn = (int)ns_to_sn(simdi - metrik.baslangic_ns);
        if (log_seviyesi == LOG_OZET && gecen_sn >= sonraki_nabiz_sn &&
            gecen_sn < cfg.calisma_suresi_sn) {
            unsigned long anlik_ur = 0;
            unsigned long anlik_tuk = 0;
            for (int i = 0; i < cfg.is_parcacigi_sayisi; i++) {
                anlik_ur += metrik.ip[i].uretilen_oge;
                anlik_tuk += metrik.ip[i].tuketilen_oge;
            }
            log_olay(&log, OLAY_SISTEM,
                     "Ilerleme (%d/%d sn) | Uretim=%lu, Tuketim=%lu, Kilitlenme=%lu",
                     gecen_sn, cfg.calisma_suresi_sn, anlik_ur, anlik_tuk,
                     metrik.kilit_kilitlenmesi_sayisi + metrik.tampon_kilitlenmesi_sayisi);
            sonraki_nabiz_sn += 15;
        }

        guvenli_bekle_ms(50, &g_durdur);
    }

    /* 7. Temiz kapanış: tüm bekleyen iş parçacıklarını uyandır ve topla */
    g_durdur = 1;
    for (int b = 0; b < cfg.tampon_sayisi; b++) {
        kanal_tumunu_uyandir(&kanallar[b]);
    }

    for (int i = 0; i < cfg.is_parcacigi_sayisi; i++) {
        if (baslatilan[i]) {
            pthread_join(threadler[i], NULL);
        }
    }

    gozcu_izlemeyi_kapat(&rag);
    metrik_bitir(&metrik);

    log_olay(&log, OLAY_SISTEM,
             "Simulasyon tamamlandi. Toplam log satiri: %lu", log.yazilan_satir);

    /* 8. Performans raporu ve isteğe bağlı CSV çıktısı */
    metrik_rapor_yazdir(&metrik, &cfg, etiket);

    if (csv_yolu != NULL && csv_yolu[0] != '\0') {
        if (metrik_csv_ekle(&metrik, &cfg, csv_yolu, etiket) == DURUM_TAMAM) {
            printf("  [CSV] Metrikler kaydedildi -> %s\n\n", csv_yolu);
        } else {
            fprintf(stderr, "Uyari: CSV dosyasina yazilamadi: %s\n", csv_yolu);
        }
    }

    /* 9. Kaynak temizliği */
    gozcu_yok_et(&rag);
    for (int b = 0; b < cfg.tampon_sayisi; b++) {
        kanal_yok_et(&kanallar[b]);
    }
    log_kapat(&log);
    metrik_yok_et(&metrik);

    return EXIT_SUCCESS;
}
