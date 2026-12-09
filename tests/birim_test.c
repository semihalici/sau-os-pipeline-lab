/*
 * birim_test.c — Yapılandırma ayrıştırıcısı, dairesel tampon bütünlüğü ve
 * Çift Katmanlı RAG/WFG kilitlenme tespiti için otomatik doğrulama takımı.
 */

#define _XOPEN_SOURCE 700

#include "../src/common/utils.h"
#include "../src/gozcu_rag.h"
#include "../src/metrik.h"
#include "../src/parser.h"
#include "../src/ring_kanal.h"

#include <assert.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int test_sayisi = 0;
static int basarili_test = 0;

#define TEST_KONTROL(kosul, ad) do { \
    test_sayisi++; \
    if (kosul) { \
        basarili_test++; \
        printf("  [BASARILI] %s\n", ad); \
    } else { \
        fprintf(stderr, "  [BASARISIZ] %s (satir %d)\n", ad, __LINE__); \
    } \
} while (0)

static void test_parser_ornek(void) {
    yapilandirma_t cfg;
    int rc = yapilandirma_yukle("configs/ornek.cfg", &cfg);
    TEST_KONTROL(rc == DURUM_TAMAM, "PDF ornek.cfg basariyla ayristirildi");
    TEST_KONTROL(cfg.tampon_sayisi == 2, "ornek.cfg 2 tampon (A, B) iceriyor");
    TEST_KONTROL(cfg.tamponlar[0].kapasite == 22 && cfg.tamponlar[1].kapasite == 12,
                 "Tampon boyutlari A[22] ve B[12] dogru okundu");
    TEST_KONTROL(cfg.calisma_suresi_sn == 20, "Calisma suresi t:20 dogru okundu");
    TEST_KONTROL(cfg.is_parcacigi_sayisi == 6, "6 is parcacigi (P1..P3, C1..C3) dogru okundu");

    int c3_idx = yapilandirma_ip_bul(&cfg, "C3");
    TEST_KONTROL(c3_idx >= 0 && cfg.is_parcaciklari[c3_idx].rol == ROL_ARA_ISLEYICI &&
                 cfg.is_parcaciklari[c3_idx].giris_tampon_id == 1 &&
                 cfg.is_parcaciklari[c3_idx].cikis_tampon_id == 0 &&
                 cfg.is_parcaciklari[c3_idx].sure_ms == 2,
                 "Ara isleyici B>C3>A ve C3:2 dogru eslestirildi");
}

static void test_parser_hatali_girdiler(void) {
    const char *gecici = "/tmp/sau_os_gecersiz_test.cfg";
    FILE *fp = fopen(gecici, "w");
    assert(fp != NULL);
    fprintf(fp, "A[5]\nt:10\nP1>A\nA>C1\nP1:5\nC1:5\n"); /* Yalnizca 2 thread (<3) */
    fclose(fp);

    yapilandirma_t cfg;
    int rc = yapilandirma_yukle(gecici, &cfg);
    TEST_KONTROL(rc == DURUM_HATA_SOZDIZIMI, "3'ten az is parcacigi iceren config reddedildi");
    remove(gecici);
}

/* Tampon veri bütünlüğü testi: üretilen her tamsayı tam bir kez tüketilmeli */
typedef struct {
    ring_kanal_t *kanal;
    int           adet;
    int           tid;
    long long     toplam;
    volatile sig_atomic_t *durdur;
} butunluk_arg_t;

static void *butunluk_uret(void *arg) {
    butunluk_arg_t *a = (butunluk_arg_t *)arg;
    for (int i = 1; i <= a->adet; i++) {
        int val = a->tid * 10000 + i;
        int rc = kanal_ekle(a->kanal, val, a->tid, "TP", NULL, NULL, NULL, a->durdur);
        assert(rc == DURUM_TAMAM);
        a->toplam += val;
    }
    return NULL;
}

static void *butunluk_tuket(void *arg) {
    butunluk_arg_t *a = (butunluk_arg_t *)arg;
    for (int i = 0; i < a->adet; i++) {
        int val = 0;
        int rc = kanal_cikar(a->kanal, &val, a->tid, "TC", NULL, NULL, NULL, a->durdur);
        assert(rc == DURUM_TAMAM);
        a->toplam += val;
    }
    return NULL;
}

static void test_tampon_veri_butunlugu(void) {
    tampon_metrik_t tm;
    memset(&tm, 0, sizeof(tm));
    ring_kanal_t kanal;
    assert(kanal_olustur(&kanal, 0, "A", 4, &tm) == DURUM_TAMAM);

    volatile sig_atomic_t durdur = 0;
    pthread_t p1, p2, c1, c2;
    butunluk_arg_t ap1 = { &kanal, 500, 1, 0, &durdur };
    butunluk_arg_t ap2 = { &kanal, 500, 2, 0, &durdur };
    butunluk_arg_t ac1 = { &kanal, 500, 3, 0, &durdur };
    butunluk_arg_t ac2 = { &kanal, 500, 4, 0, &durdur };

    pthread_create(&p1, NULL, butunluk_uret, &ap1);
    pthread_create(&p2, NULL, butunluk_uret, &ap2);
    pthread_create(&c1, NULL, butunluk_tuket, &ac1);
    pthread_create(&c2, NULL, butunluk_tuket, &ac2);

    pthread_join(p1, NULL);
    pthread_join(p2, NULL);
    pthread_join(c1, NULL);
    pthread_join(c2, NULL);

    long long uretilen_top = ap1.toplam + ap2.toplam;
    long long tuketilen_top = ac1.toplam + ac2.toplam;
    TEST_KONTROL(uretilen_top == tuketilen_top && tm.toplam_ekleme == 1000 &&
                 tm.toplam_cikarma == 1000 && kanal_anlik_doluluk(&kanal, NULL) == 0,
                 "Coklu thread stres testinde 0 kayip / 0 bozulma (1000 oge birebir eslesti)");

    kanal_yok_et(&kanal);
}

static int sahte_doluluk_dolu(void *baglam, int kaynak_id, int *kapasite_cikti) {
    (void)baglam;
    (void)kaynak_id;
    if (kapasite_cikti != NULL) *kapasite_cikti = 5;
    return 5; /* Her iki tampon da tam dolu */
}

static void test_rag_wfg_dongu_tespiti(void) {
    yapilandirma_t cfg;
    memset(&cfg, 0, sizeof(cfg));
    cfg.tampon_sayisi = 3;
    snprintf(cfg.tamponlar[0].ad, MAKS_AD_UZUNLUK, "A");
    cfg.tamponlar[0].kapasite = 5;
    snprintf(cfg.tamponlar[1].ad, MAKS_AD_UZUNLUK, "B");
    cfg.tamponlar[1].kapasite = 5;
    snprintf(cfg.tamponlar[2].ad, MAKS_AD_UZUNLUK, "C");
    cfg.tamponlar[2].kapasite = 5;

    cfg.is_parcacigi_sayisi = 3;
    for (int i = 0; i < 3; i++) {
        cfg.is_parcaciklari[i].id = i;
        snprintf(cfg.is_parcaciklari[i].ad, MAKS_AD_UZUNLUK, "T%d", i + 1);
        cfg.is_parcaciklari[i].rol = ROL_ARA_ISLEYICI;
        cfg.is_parcaciklari[i].giris_tampon_id = i;
        cfg.is_parcaciklari[i].cikis_tampon_id = (i + 1) % 3;
    }

    metrik_deposu_t metrik;
    metrik_baslat(&metrik, 3, 3);
    gozcu_rag_t rag;
    assert(gozcu_baslat(&rag, &cfg, NULL, &metrik, 0, 20, NULL, NULL,
                        sahte_doluluk_dolu, NULL) == DURUM_TAMAM);

    /* Senaryo 1: Döngüsüz zincir (T0 -> T1, T1 çalışıyor) => 0 kilitlenme */
    rag_kilit_alindi(&rag, 1, 0);
    rag_kilit_bekle(&rag, 0, 0);
    int bulunan0 = gozcu_tek_tarama_yap(&rag);
    TEST_KONTROL(bulunan0 == 0 && metrik.kilit_kilitlenmesi_sayisi == 0,
                 "Dongusuz beklemede yanlis pozitif (false positive) uretilmedi");

    /* Senaryo 2: 3'lü kilit döngüsü T0 -> T1 -> T2 -> T0 */
    rag_kilit_alindi(&rag, 0, 2); /* T0, C'yi tutar; A'yi bekler */
    rag_kilit_alindi(&rag, 1, 0); /* T1, A'yi tutar */
    rag_kilit_alindi(&rag, 2, 1); /* T2, B'yi tutar */
    rag_kilit_bekle(&rag, 0, 0);  /* T0 -> T1 */
    rag_kilit_bekle(&rag, 1, 1);  /* T1 -> T2 */
    rag_kilit_bekle(&rag, 2, 2);  /* T2 -> T0 */
    int bulunan1 = gozcu_tek_tarama_yap(&rag);
    int bulunan2 = gozcu_tek_tarama_yap(&rag); /* Tekilleştirme testi */
    TEST_KONTROL(bulunan1 == 1 && bulunan2 == 0 && metrik.kilit_kilitlenmesi_sayisi == 1,
                 "3'lu WFG dongusu yakalandi ve cift sayim yapilmadi");

    /* Senaryo 3: Katman 2 — Tampon düzeyi döngüsel bekleme A[DOLU]->B[DOLU]->C[DOLU]->A */
    rag_kilit_birakildi(&rag, 0, 2);
    rag_kilit_birakildi(&rag, 1, 0);
    rag_kilit_birakildi(&rag, 2, 1);
    rag_tampon_bekle(&rag, 0, 1, 1); /* A tuketicisi T0, B dolu bekliyor */
    rag_tampon_bekle(&rag, 1, 2, 1); /* B tuketicisi T1, C dolu bekliyor */
    rag_tampon_bekle(&rag, 2, 0, 1); /* C tuketicisi T2, A dolu bekliyor */
    int bulunan3 = gozcu_tek_tarama_yap(&rag);
    TEST_KONTROL(bulunan3 == 1 && metrik.tampon_kilitlenmesi_sayisi == 1,
                 "Katman 2 tampon duzeyi dongusel bekleme yakalandi");

    gozcu_yok_et(&rag);
    metrik_yok_et(&metrik);
}

int main(void) {
    printf("======================================================================\n");
    printf("  OTOMATIK BIRIM TESTLERI\n");
    printf("======================================================================\n");

    test_parser_ornek();
    test_parser_hatali_girdiler();
    test_tampon_veri_butunlugu();
    test_rag_wfg_dongu_tespiti();

    printf("----------------------------------------------------------------------\n");
    printf("  Sonuc: %d / %d test basarili.\n", basarili_test, test_sayisi);
    printf("======================================================================\n");

    return (basarili_test == test_sayisi) ? EXIT_SUCCESS : EXIT_FAILURE;
}
