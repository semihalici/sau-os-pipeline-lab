/*
 * parser.c — İki geçişli, satır sırasından bağımsız yapılandırma ayrıştırıcısı.
 *
 * İki geçişli tasarım sayesinde iş parçacığı bağlantı satırları ("P1>A", "A>C1")
 * önek ("P"/"C") varsayımına bağlı kalmadan tanımlı tampon adlarıyla kesin
 * biçimde sınıflandırılır ve zamanlama satırları ("P1:2") herhangi bir sırada
 * yazılabilir.
 */

#define _XOPEN_SOURCE 700

#include "parser.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char **satirlar;
    int   *satir_nolari;
    int    adet;
    int    kapasite;
} ham_satirlar_t;

static void ham_satirlar_serbest(ham_satirlar_t *liste) {
    if (liste == NULL) {
        return;
    }
    for (int i = 0; i < liste->adet; i++) {
        free(liste->satirlar[i]);
    }
    free(liste->satirlar);
    free(liste->satir_nolari);
    liste->satirlar = NULL;
    liste->satir_nolari = NULL;
    liste->adet = 0;
    liste->kapasite = 0;
}

static int ham_satir_ekle(ham_satirlar_t *liste, const char *metin, int satir_no) {
    if (liste->adet >= liste->kapasite) {
        int yeni_kap = (liste->kapasite == 0) ? 32 : liste->kapasite * 2;
        char **yeni_satirlar = (char **)realloc(liste->satirlar, (size_t)yeni_kap * sizeof(char *));
        if (yeni_satirlar == NULL) {
            return DURUM_HATA_BELLEK;
        }
        liste->satirlar = yeni_satirlar;

        int *yeni_nolar = (int *)realloc(liste->satir_nolari, (size_t)yeni_kap * sizeof(int));
        if (yeni_nolar == NULL) {
            return DURUM_HATA_BELLEK;
        }
        liste->satir_nolari = yeni_nolar;
        liste->kapasite = yeni_kap;
    }

    size_t uzunluk = strlen(metin);
    char *kopya = (char *)malloc(uzunluk + 1);
    if (kopya == NULL) {
        return DURUM_HATA_BELLEK;
    }
    memcpy(kopya, metin, uzunluk + 1);

    liste->satirlar[liste->adet] = kopya;
    liste->satir_nolari[liste->adet] = satir_no;
    liste->adet++;
    return DURUM_TAMAM;
}

int yapilandirma_tampon_bul(const yapilandirma_t *cfg, const char *ad) {
    if (cfg == NULL || ad == NULL) {
        return -1;
    }
    for (int i = 0; i < cfg->tampon_sayisi; i++) {
        if (strcmp(cfg->tamponlar[i].ad, ad) == 0) {
            return i;
        }
    }
    return -1;
}

int yapilandirma_ip_bul(const yapilandirma_t *cfg, const char *ad) {
    if (cfg == NULL || ad == NULL) {
        return -1;
    }
    for (int i = 0; i < cfg->is_parcacigi_sayisi; i++) {
        if (strcmp(cfg->is_parcaciklari[i].ad, ad) == 0) {
            return i;
        }
    }
    return -1;
}

static int tampon_ekle(yapilandirma_t *cfg, const char *ad, int kapasite, int satir_no) {
    if (ad[0] == '\0' || strlen(ad) >= MAKS_AD_UZUNLUK) {
        fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Geçersiz tampon adı.\n", satir_no);
        return DURUM_HATA_SOZDIZIMI;
    }
    if (kapasite <= 0) {
        fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Tampon '%s' boyutu pozitif olmalıdır (%d).\n",
                satir_no, ad, kapasite);
        return DURUM_HATA_SOZDIZIMI;
    }
    if (yapilandirma_tampon_bul(cfg, ad) >= 0) {
        fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Tampon '%s' birden fazla kez tanımlandı.\n",
                satir_no, ad);
        return DURUM_HATA_SOZDIZIMI;
    }
    if (cfg->tampon_sayisi >= MAKS_TAMPON) {
        fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Azami tampon sayısı (%d) aşıldı.\n",
                satir_no, MAKS_TAMPON);
        return DURUM_HATA_SOZDIZIMI;
    }

    tampon_tanimi_t *t = &cfg->tamponlar[cfg->tampon_sayisi];
    t->id = cfg->tampon_sayisi;
    snprintf(t->ad, sizeof(t->ad), "%s", ad);
    t->kapasite = kapasite;
    cfg->tampon_sayisi++;
    return DURUM_TAMAM;
}

static int ip_ekle(yapilandirma_t *cfg, const char *ad, is_parcacigi_rol_t rol,
                   int giris_id, int cikis_id, int satir_no) {
    if (ad[0] == '\0' || strlen(ad) >= MAKS_AD_UZUNLUK) {
        fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Geçersiz iş parçacığı adı.\n", satir_no);
        return DURUM_HATA_SOZDIZIMI;
    }
    if (yapilandirma_tampon_bul(cfg, ad) >= 0) {
        fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] İş parçacığı adı '%s' bir tampon adıyla çakışıyor.\n",
                satir_no, ad);
        return DURUM_HATA_SOZDIZIMI;
    }
    if (yapilandirma_ip_bul(cfg, ad) >= 0) {
        fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] İş parçacığı '%s' birden fazla kez tanımlandı.\n",
                satir_no, ad);
        return DURUM_HATA_SOZDIZIMI;
    }
    if (cfg->is_parcacigi_sayisi >= MAKS_IS_PARCACIGI) {
        fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Azami iş parçacığı sayısı (%d) aşıldı.\n",
                satir_no, MAKS_IS_PARCACIGI);
        return DURUM_HATA_SOZDIZIMI;
    }

    is_parcacigi_tanimi_t *ip = &cfg->is_parcaciklari[cfg->is_parcacigi_sayisi];
    ip->id = cfg->is_parcacigi_sayisi;
    snprintf(ip->ad, sizeof(ip->ad), "%s", ad);
    ip->rol = rol;
    ip->giris_tampon_id = giris_id;
    ip->cikis_tampon_id = cikis_id;
    ip->sure_ms = 0;
    ip->sure_tanimli = 0;
    cfg->is_parcacigi_sayisi++;
    return DURUM_TAMAM;
}

static int baglanti_ayristir(yapilandirma_t *cfg, char *satir, int satir_no) {
    char *ilk = strchr(satir, '>');
    char *ikinci = (ilk != NULL) ? strchr(ilk + 1, '>') : NULL;

    if (ikinci != NULL) {
        /* 3 parçalı ara işleyici: B>C3>A */
        if (strchr(ikinci + 1, '>') != NULL) {
            fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Desteklenmeyen çoklu '>' zinciri: %s\n",
                    satir_no, satir);
            return DURUM_HATA_SOZDIZIMI;
        }
        *ilk = '\0';
        *ikinci = '\0';

        char *sol = bosluk_kirp(satir);
        char *orta = bosluk_kirp(ilk + 1);
        char *sag = bosluk_kirp(ikinci + 1);

        int giris_id = yapilandirma_tampon_bul(cfg, sol);
        int cikis_id = yapilandirma_tampon_bul(cfg, sag);
        if (giris_id < 0 || cikis_id < 0) {
            fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Ara işleyici '%s' tanımsız tampona bağlı (%s -> %s).\n",
                    satir_no, orta, sol, sag);
            return DURUM_HATA_SOZDIZIMI;
        }
        return ip_ekle(cfg, orta, ROL_ARA_ISLEYICI, giris_id, cikis_id, satir_no);
    }

    /* 2 parçalı bağlantı: P1>A (üretici) veya A>C1 (tüketici) */
    *ilk = '\0';
    char *sol = bosluk_kirp(satir);
    char *sag = bosluk_kirp(ilk + 1);

    int sol_tampon = yapilandirma_tampon_bul(cfg, sol);
    int sag_tampon = yapilandirma_tampon_bul(cfg, sag);

    if (sol_tampon >= 0 && sag_tampon < 0) {
        return ip_ekle(cfg, sag, ROL_TUKETICI, sol_tampon, -1, satir_no);
    }
    if (sag_tampon >= 0 && sol_tampon < 0) {
        return ip_ekle(cfg, sol, ROL_URETICI, -1, sag_tampon, satir_no);
    }

    fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Geçersiz bağlantı '%s>%s' (tampon tanımı eksik veya belirsiz).\n",
            satir_no, sol, sag);
    return DURUM_HATA_SOZDIZIMI;
}

int yapilandirma_yukle(const char *dosya_yolu, yapilandirma_t *cfg) {
    if (dosya_yolu == NULL || cfg == NULL) {
        return DURUM_HATA_ARG;
    }

    memset(cfg, 0, sizeof(*cfg));
    FILE *fp = fopen(dosya_yolu, "r");
    if (fp == NULL) {
        fprintf(stderr, "[Ayrıştırıcı Hata] Yapılandırma dosyası açılamadı: %s\n", dosya_yolu);
        return DURUM_HATA_DOSYA;
    }

    ham_satirlar_t satirlar = {0};
    char tampon[MAKS_SATIR_UZUNLUK];
    int satir_no = 0;
    int durum = DURUM_TAMAM;

    while (fgets(tampon, sizeof(tampon), fp) != NULL) {
        satir_no++;
        yorum_temizle(tampon);
        char *temiz = bosluk_kirp(tampon);
        if (temiz[0] == '\0') {
            continue;
        }
        durum = ham_satir_ekle(&satirlar, temiz, satir_no);
        if (durum != DURUM_TAMAM) {
            fclose(fp);
            ham_satirlar_serbest(&satirlar);
            return durum;
        }
    }
    fclose(fp);

    /*
     * 1. GEÇİŞ: Tampon tanımlarını (A[22]), çalışma süresini (t:20) ve
     * isteğe bağlı mod yönergelerini (mod:kilitlenme) ayıkla.
     */
    for (int i = 0; i < satirlar.adet; i++) {
        char kopya[MAKS_SATIR_UZUNLUK];
        snprintf(kopya, sizeof(kopya), "%s", satirlar.satirlar[i]);
        int no = satirlar.satir_nolari[i];

        char *ac = strchr(kopya, '[');
        if (ac != NULL) {
            char *kapa = strchr(ac + 1, ']');
            if (kapa == NULL || *(bosluk_kirp(kapa + 1)) != '\0') {
                fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Bozuk tampon tanımı: %s\n",
                        no, satirlar.satirlar[i]);
                ham_satirlar_serbest(&satirlar);
                return DURUM_HATA_SOZDIZIMI;
            }
            *ac = '\0';
            *kapa = '\0';
            char *ad = bosluk_kirp(kopya);
            char *boyut_str = bosluk_kirp(ac + 1);
            int boyut = 0;
            if (tam_sayi_oku(boyut_str, &boyut) != 0) {
                fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Geçersiz tampon boyutu: '%s'\n",
                        no, boyut_str);
                ham_satirlar_serbest(&satirlar);
                return DURUM_HATA_SOZDIZIMI;
            }
            durum = tampon_ekle(cfg, ad, boyut, no);
            if (durum != DURUM_TAMAM) {
                ham_satirlar_serbest(&satirlar);
                return durum;
            }
            continue;
        }

        char *iki_nokta = strchr(kopya, ':');
        if (iki_nokta != NULL) {
            *iki_nokta = '\0';
            char *anahtar = bosluk_kirp(kopya);
            char *deger = bosluk_kirp(iki_nokta + 1);

            if (strcmp(anahtar, "t") == 0) {
                int sn = 0;
                if (tam_sayi_oku(deger, &sn) != 0 || sn <= 0) {
                    fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Geçersiz çalışma süresi (t): '%s'\n",
                            no, deger);
                    ham_satirlar_serbest(&satirlar);
                    return DURUM_HATA_SOZDIZIMI;
                }
                cfg->calisma_suresi_sn = sn;
            } else if (strcmp(anahtar, "mod") == 0) {
                if (strcmp(deger, "kilitlenme") == 0) {
                    cfg->kilitlenme_modu = 1;
                } else if (strcmp(deger, "normal") == 0) {
                    cfg->kilitlenme_modu = 0;
                } else {
                    fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Bilinmeyen mod: '%s'\n", no, deger);
                    ham_satirlar_serbest(&satirlar);
                    return DURUM_HATA_SOZDIZIMI;
                }
            }
        }
    }

    /*
     * 2. GEÇİŞ: İş parçacığı topolojisini (P1>A, A>C1, B>C3>A) oluştur.
     */
    for (int i = 0; i < satirlar.adet; i++) {
        if (strchr(satirlar.satirlar[i], '>') == NULL) {
            continue;
        }
        char kopya[MAKS_SATIR_UZUNLUK];
        snprintf(kopya, sizeof(kopya), "%s", satirlar.satirlar[i]);
        durum = baglanti_ayristir(cfg, kopya, satirlar.satir_nolari[i]);
        if (durum != DURUM_TAMAM) {
            ham_satirlar_serbest(&satirlar);
            return durum;
        }
    }

    /*
     * 3. GEÇİŞ: İş parçacığı sürelerini (P1:2, C1:2) eşleştir ve tanınmayan
     * satırları yakala.
     */
    for (int i = 0; i < satirlar.adet; i++) {
        const char *ham = satirlar.satirlar[i];
        int no = satirlar.satir_nolari[i];

        if (strchr(ham, '[') != NULL || strchr(ham, '>') != NULL) {
            continue;
        }

        char kopya[MAKS_SATIR_UZUNLUK];
        snprintf(kopya, sizeof(kopya), "%s", ham);
        char *iki_nokta = strchr(kopya, ':');
        if (iki_nokta == NULL) {
            fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Tanınmayan yapılandırma ifadesi: %s\n",
                    no, ham);
            ham_satirlar_serbest(&satirlar);
            return DURUM_HATA_SOZDIZIMI;
        }

        *iki_nokta = '\0';
        char *anahtar = bosluk_kirp(kopya);
        char *deger = bosluk_kirp(iki_nokta + 1);

        if (strcmp(anahtar, "t") == 0 || strcmp(anahtar, "mod") == 0) {
            continue;
        }

        int ip_idx = yapilandirma_ip_bul(cfg, anahtar);
        if (ip_idx < 0) {
            fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Süresi verilen '%s' için bağlantı tanımı bulunamadı.\n",
                    no, anahtar);
            ham_satirlar_serbest(&satirlar);
            return DURUM_HATA_SOZDIZIMI;
        }

        int ms = 0;
        if (tam_sayi_oku(deger, &ms) != 0 || ms < 0) {
            fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] '%s' için geçersiz süre (ms): '%s'\n",
                    no, anahtar, deger);
            ham_satirlar_serbest(&satirlar);
            return DURUM_HATA_SOZDIZIMI;
        }

        cfg->is_parcaciklari[ip_idx].sure_ms = ms;
        cfg->is_parcaciklari[ip_idx].sure_tanimli = 1;
    }

    ham_satirlar_serbest(&satirlar);

    /* Genel anlamsal doğrulamalar */
    if (cfg->tampon_sayisi == 0) {
        fprintf(stderr, "[Ayrıştırıcı Hata] En az bir tampon tanımlanmalıdır.\n");
        return DURUM_HATA_SOZDIZIMI;
    }
    if (cfg->calisma_suresi_sn <= 0) {
        fprintf(stderr, "[Ayrıştırıcı Hata] Geçerli bir çalışma süresi (t:<sn>) tanımlanmamış.\n");
        return DURUM_HATA_SOZDIZIMI;
    }
    if (cfg->is_parcacigi_sayisi < MIN_IS_PARCACIGI) {
        fprintf(stderr, "[Ayrıştırıcı Hata] En az %d iş parçacığı gereklidir (bulunan: %d).\n",
                MIN_IS_PARCACIGI, cfg->is_parcacigi_sayisi);
        return DURUM_HATA_SOZDIZIMI;
    }

    for (int i = 0; i < cfg->is_parcacigi_sayisi; i++) {
        if (!cfg->is_parcaciklari[i].sure_tanimli) {
            fprintf(stderr, "[Ayrıştırıcı Hata] '%s' iş parçacığının zamanlama süresi (ms) eksik.\n",
                    cfg->is_parcaciklari[i].ad);
            return DURUM_HATA_SOZDIZIMI;
        }
    }

    return DURUM_TAMAM;
}

void yapilandirma_yazdir(const yapilandirma_t *cfg) {
    if (cfg == NULL) {
        return;
    }

    printf("======================================================================\n");
    printf("  YAPILANDIRMA OZETI\n");
    printf("======================================================================\n");
    printf("  Calisma Suresi : %d sn\n", cfg->calisma_suresi_sn);
    printf("  Calisma Modu   : %s\n",
           cfg->kilitlenme_modu ? "Yapay Kilitlenme (Zit Kilit Sirasi)" : "Normal Eszamanli");
    printf("  Tamponlar (%d)  : ", cfg->tampon_sayisi);
    for (int i = 0; i < cfg->tampon_sayisi; i++) {
        printf("%s[%d]%s", cfg->tamponlar[i].ad, cfg->tamponlar[i].kapasite,
               (i + 1 < cfg->tampon_sayisi) ? ", " : "\n");
    }

    int uretici_say = 0;
    int tuketici_say = 0;
    int ara_say = 0;
    for (int i = 0; i < cfg->is_parcacigi_sayisi; i++) {
        if (cfg->is_parcaciklari[i].rol == ROL_URETICI) {
            uretici_say++;
        } else if (cfg->is_parcaciklari[i].rol == ROL_TUKETICI) {
            tuketici_say++;
        } else {
            ara_say++;
        }
    }
    printf("  Is Parcacigi   : %d toplam (%d Uretici, %d Saf Tuketici, %d Ara Isleyici)\n",
           cfg->is_parcacigi_sayisi, uretici_say, tuketici_say, ara_say);
    printf("----------------------------------------------------------------------\n");

    for (int i = 0; i < cfg->is_parcacigi_sayisi; i++) {
        const is_parcacigi_tanimi_t *ip = &cfg->is_parcaciklari[i];
        if (ip->rol == ROL_URETICI) {
            printf("    %-8s | Uretici      | -> %-6s      | Aralik: %4d ms\n",
                   ip->ad, cfg->tamponlar[ip->cikis_tampon_id].ad, ip->sure_ms);
        } else if (ip->rol == ROL_TUKETICI) {
            printf("    %-8s | Tuketici     | %-6s ->     | Islem : %4d ms\n",
                   ip->ad, cfg->tamponlar[ip->giris_tampon_id].ad, ip->sure_ms);
        } else {
            printf("    %-8s | Ara Isleyici | %-4s -> %-4s  | Islem : %4d ms\n",
                   ip->ad,
                   cfg->tamponlar[ip->giris_tampon_id].ad,
                   cfg->tamponlar[ip->cikis_tampon_id].ad,
                   ip->sure_ms);
        }
    }
    printf("======================================================================\n");
}
