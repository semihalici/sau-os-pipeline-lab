/*
 * parser.c — Sonlu durumlu sözcük çözümleyici (mini lexer) ve token tabanlı
 * iki geçişli yapılandırma ayrıştırıcısı.
 *
 * Her satır önce belirteç (token) dizisine dönüştürülür:
 *   SOZ_KIMLIK, SOZ_SAYI, SOZ_SOL_KOSE ('['), SOZ_SAG_KOSE (']'),
 *   SOZ_OK ('>'), SOZ_IKI_NOKTA (':').
 * Ardından üç ayrı geçişle tamponlar, iş parçacığı topolojisi ve zamanlamalar
 * satır sırasından bağımsız ve katı sözdizimi denetimiyle doğrulanır.
 */

#define _XOPEN_SOURCE 700

#include "parser.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAKS_SATIR_SOZCUK 12

typedef enum {
    SOZ_KIMLIK    = 0,
    SOZ_SAYI      = 1,
    SOZ_SOL_KOSE  = 2,
    SOZ_SAG_KOSE  = 3,
    SOZ_OK        = 4,
    SOZ_IKI_NOKTA = 5
} sozcuk_turu_t;

typedef struct {
    sozcuk_turu_t tur;
    char          metin[MAKS_AD_UZUNLUK];
    int           sayi_degeri;
} sozcuk_t;

typedef struct {
    sozcuk_t sozcukler[MAKS_SATIR_SOZCUK];
    int      adet;
    int      satir_no;
} token_satiri_t;

typedef struct {
    token_satiri_t *elemanlar;
    int             adet;
    int             kapasite;
} token_listesi_t;

static void token_listesi_serbest(token_listesi_t *liste) {
    if (liste == NULL) {
        return;
    }
    free(liste->elemanlar);
    liste->elemanlar = NULL;
    liste->adet = 0;
    liste->kapasite = 0;
}

static int token_satiri_ekle(token_listesi_t *liste, const token_satiri_t *satir) {
    if (liste->adet >= liste->kapasite) {
        int yeni_kap = (liste->kapasite == 0) ? 32 : liste->kapasite * 2;
        token_satiri_t *yeni = (token_satiri_t *)realloc(
            liste->elemanlar, (size_t)yeni_kap * sizeof(token_satiri_t));
        if (yeni == NULL) {
            return DURUM_HATA_BELLEK;
        }
        liste->elemanlar = yeni;
        liste->kapasite = yeni_kap;
    }
    liste->elemanlar[liste->adet++] = *satir;
    return DURUM_TAMAM;
}

/*
 * Satırı karakter-karakter tarayıp token dizisi üretir.
 * Satır içi "//" yorumuna rastlandığında taramayı temizce sonlandırır.
 */
static int satiri_cozumle(const char *ham, int satir_no, token_satiri_t *cikti) {
    memset(cikti, 0, sizeof(*cikti));
    cikti->satir_no = satir_no;

    const char *p = ham;
    while (*p != '\0') {
        while (*p != '\0' && isspace((unsigned char)*p)) {
            p++;
        }
        if (*p == '\0') {
            break;
        }
        if (p[0] == '/' && p[1] == '/') {
            break; /* Yorum başlangıcı */
        }

        if (cikti->adet >= MAKS_SATIR_SOZCUK) {
            fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Satırda beklenenden fazla belirteç var.\n",
                    satir_no);
            return DURUM_HATA_SOZDIZIMI;
        }

        sozcuk_t *s = &cikti->sozcukler[cikti->adet];

        if (*p == '[') {
            s->tur = SOZ_SOL_KOSE;
            snprintf(s->metin, sizeof(s->metin), "[");
            cikti->adet++;
            p++;
        } else if (*p == ']') {
            s->tur = SOZ_SAG_KOSE;
            snprintf(s->metin, sizeof(s->metin), "]");
            cikti->adet++;
            p++;
        } else if (*p == '>') {
            s->tur = SOZ_OK;
            snprintf(s->metin, sizeof(s->metin), ">");
            cikti->adet++;
            p++;
        } else if (*p == ':') {
            s->tur = SOZ_IKI_NOKTA;
            snprintf(s->metin, sizeof(s->metin), ":");
            cikti->adet++;
            p++;
        } else if (isdigit((unsigned char)*p) ||
                   (*p == '-' && isdigit((unsigned char)p[1]))) {
            /* Tam sayı belirteci */
            char buf[MAKS_AD_UZUNLUK];
            size_t len = 0;
            if (*p == '-') {
                buf[len++] = *p++;
            }
            while (isdigit((unsigned char)*p) && len + 1 < sizeof(buf)) {
                buf[len++] = *p++;
            }
            buf[len] = '\0';
            if (isalpha((unsigned char)*p) || *p == '_') {
                fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Geçersiz sayısal ifade: '%s%c...'\n",
                        satir_no, buf, *p);
                return DURUM_HATA_SOZDIZIMI;
            }
            int deger = 0;
            if (tam_sayi_oku(buf, &deger) != 0) {
                fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Sayı taşması veya bozuk değer: '%s'\n",
                        satir_no, buf);
                return DURUM_HATA_SOZDIZIMI;
            }
            s->tur = SOZ_SAYI;
            snprintf(s->metin, sizeof(s->metin), "%s", buf);
            s->sayi_degeri = deger;
            cikti->adet++;
        } else if (isalpha((unsigned char)*p) || *p == '_') {
            /* Kimlik (tampon, iş parçacığı veya yönerge adı) */
            size_t len = 0;
            while ((isalnum((unsigned char)*p) || *p == '_') && len + 1 < sizeof(s->metin)) {
                s->metin[len++] = *p++;
            }
            s->metin[len] = '\0';
            s->tur = SOZ_KIMLIK;
            cikti->adet++;
        } else {
            fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Beklenmeyen karakter: '%c'\n",
                    satir_no, *p);
            return DURUM_HATA_SOZDIZIMI;
        }
    }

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

static int tampon_kaydet(yapilandirma_t *cfg, const char *ad, int kapasite, int satir_no) {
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

static int ip_kaydet(yapilandirma_t *cfg, const char *ad, is_parcacigi_rol_t rol,
                     int giris_id, int cikis_id, int satir_no) {
    if (yapilandirma_tampon_bul(cfg, ad) >= 0) {
        fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] '%s' adı bir tampon adıyla çakışıyor.\n",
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

    token_listesi_t liste = {0};
    char satir_buf[MAKS_SATIR_UZUNLUK];
    int satir_no = 0;

    while (fgets(satir_buf, sizeof(satir_buf), fp) != NULL) {
        satir_no++;
        token_satiri_t ts;
        int rc = satiri_cozumle(satir_buf, satir_no, &ts);
        if (rc != DURUM_TAMAM) {
            fclose(fp);
            token_listesi_serbest(&liste);
            return rc;
        }
        if (ts.adet == 0) {
            continue; /* Boş veya yalnızca yorum satırı */
        }
        rc = token_satiri_ekle(&liste, &ts);
        if (rc != DURUM_TAMAM) {
            fclose(fp);
            token_listesi_serbest(&liste);
            return rc;
        }
    }
    fclose(fp);

    /*
     * 1. GEÇİŞ: Tampon tanımlarını (KIMLIK '[' SAYI ']'), t süresini
     * (t ':' SAYI) ve isteğe bağlı mod yönergesini (mod ':' KIMLIK) işle.
     */
    for (int i = 0; i < liste.adet; i++) {
        const token_satiri_t *ts = &liste.elemanlar[i];
        const sozcuk_t *s = ts->sozcukler;

        if (ts->adet == 4 &&
            s[0].tur == SOZ_KIMLIK &&
            s[1].tur == SOZ_SOL_KOSE &&
            s[2].tur == SOZ_SAYI &&
            s[3].tur == SOZ_SAG_KOSE) {
            int rc = tampon_kaydet(cfg, s[0].metin, s[2].sayi_degeri, ts->satir_no);
            if (rc != DURUM_TAMAM) {
                token_listesi_serbest(&liste);
                return rc;
            }
        } else if (ts->adet == 3 &&
                   s[0].tur == SOZ_KIMLIK &&
                   s[1].tur == SOZ_IKI_NOKTA) {
            if (strcmp(s[0].metin, "t") == 0) {
                if (s[2].tur != SOZ_SAYI || s[2].sayi_degeri <= 0) {
                    fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Geçersiz çalışma süresi (t).\n",
                            ts->satir_no);
                    token_listesi_serbest(&liste);
                    return DURUM_HATA_SOZDIZIMI;
                }
                cfg->calisma_suresi_sn = s[2].sayi_degeri;
            } else if (strcmp(s[0].metin, "mod") == 0) {
                if (s[2].tur != SOZ_KIMLIK) {
                    fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Geçersiz mod değeri.\n", ts->satir_no);
                    token_listesi_serbest(&liste);
                    return DURUM_HATA_SOZDIZIMI;
                }
                if (strcmp(s[2].metin, "kilitlenme") == 0) {
                    cfg->kilitlenme_modu = 1;
                } else if (strcmp(s[2].metin, "normal") == 0) {
                    cfg->kilitlenme_modu = 0;
                } else {
                    fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Bilinmeyen mod: '%s'\n",
                            ts->satir_no, s[2].metin);
                    token_listesi_serbest(&liste);
                    return DURUM_HATA_SOZDIZIMI;
                }
            }
        }
    }

    /*
     * 2. GEÇİŞ: Bağlantı kurallarını çözümle:
     *   - KIMLIK '>' KIMLIK            (üretici veya saf tüketici)
     *   - KIMLIK '>' KIMLIK '>' KIMLIK (ara işleyici: B>C3>A)
     */
    for (int i = 0; i < liste.adet; i++) {
        const token_satiri_t *ts = &liste.elemanlar[i];
        const sozcuk_t *s = ts->sozcukler;

        if (ts->adet == 5 &&
            s[0].tur == SOZ_KIMLIK && s[1].tur == SOZ_OK &&
            s[2].tur == SOZ_KIMLIK && s[3].tur == SOZ_OK &&
            s[4].tur == SOZ_KIMLIK) {
            int giris_id = yapilandirma_tampon_bul(cfg, s[0].metin);
            int cikis_id = yapilandirma_tampon_bul(cfg, s[4].metin);
            if (giris_id < 0 || cikis_id < 0) {
                fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Ara işleyici '%s' tanımsız tampona bağlı (%s -> %s).\n",
                        ts->satir_no, s[2].metin, s[0].metin, s[4].metin);
                token_listesi_serbest(&liste);
                return DURUM_HATA_SOZDIZIMI;
            }
            int rc = ip_kaydet(cfg, s[2].metin, ROL_ARA_ISLEYICI, giris_id, cikis_id, ts->satir_no);
            if (rc != DURUM_TAMAM) {
                token_listesi_serbest(&liste);
                return rc;
            }
        } else if (ts->adet == 3 &&
                   s[0].tur == SOZ_KIMLIK && s[1].tur == SOZ_OK &&
                   s[2].tur == SOZ_KIMLIK) {
            int sol_t = yapilandirma_tampon_bul(cfg, s[0].metin);
            int sag_t = yapilandirma_tampon_bul(cfg, s[2].metin);
            int rc = DURUM_HATA_SOZDIZIMI;

            if (sol_t >= 0 && sag_t < 0) {
                rc = ip_kaydet(cfg, s[2].metin, ROL_TUKETICI, sol_t, -1, ts->satir_no);
            } else if (sag_t >= 0 && sol_t < 0) {
                rc = ip_kaydet(cfg, s[0].metin, ROL_URETICI, -1, sag_t, ts->satir_no);
            } else {
                fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Geçersiz bağlantı '%s>%s' (tampon tanımı eksik/belirsiz).\n",
                        ts->satir_no, s[0].metin, s[2].metin);
            }
            if (rc != DURUM_TAMAM) {
                token_listesi_serbest(&liste);
                return rc;
            }
        }
    }

    /*
     * 3. GEÇİŞ: İş parçacığı sürelerini (KIMLIK ':' SAYI) eşleştir ve dilbilgisi
     * dışı satırları yakala.
     */
    for (int i = 0; i < liste.adet; i++) {
        const token_satiri_t *ts = &liste.elemanlar[i];
        const sozcuk_t *s = ts->sozcukler;

        int tampon_kurali = (ts->adet == 4 && s[0].tur == SOZ_KIMLIK &&
                             s[1].tur == SOZ_SOL_KOSE && s[2].tur == SOZ_SAYI &&
                             s[3].tur == SOZ_SAG_KOSE);
        int bag2_kurali   = (ts->adet == 3 && s[0].tur == SOZ_KIMLIK &&
                             s[1].tur == SOZ_OK && s[2].tur == SOZ_KIMLIK);
        int bag3_kurali   = (ts->adet == 5 && s[0].tur == SOZ_KIMLIK &&
                             s[1].tur == SOZ_OK && s[2].tur == SOZ_KIMLIK &&
                             s[3].tur == SOZ_OK && s[4].tur == SOZ_KIMLIK);

        if (tampon_kurali || bag2_kurali || bag3_kurali) {
            continue;
        }

        if (ts->adet == 3 && s[0].tur == SOZ_KIMLIK && s[1].tur == SOZ_IKI_NOKTA) {
            if (strcmp(s[0].metin, "t") == 0 || strcmp(s[0].metin, "mod") == 0) {
                continue;
            }
            if (s[2].tur != SOZ_SAYI || s[2].sayi_degeri < 0) {
                fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] '%s' için geçersiz süre (ms).\n",
                        ts->satir_no, s[0].metin);
                token_listesi_serbest(&liste);
                return DURUM_HATA_SOZDIZIMI;
            }
            int idx = yapilandirma_ip_bul(cfg, s[0].metin);
            if (idx < 0) {
                fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Süresi verilen '%s' iş parçacığı tanımlı değil.\n",
                        ts->satir_no, s[0].metin);
                token_listesi_serbest(&liste);
                return DURUM_HATA_SOZDIZIMI;
            }
            cfg->is_parcaciklari[idx].sure_ms = s[2].sayi_degeri;
            cfg->is_parcaciklari[idx].sure_tanimli = 1;
            continue;
        }

        fprintf(stderr, "[Ayrıştırıcı Hata - Satır %d] Dilbilgisi kurallarına uymayan yapılandırma satırı.\n",
                ts->satir_no);
        token_listesi_serbest(&liste);
        return DURUM_HATA_SOZDIZIMI;
    }

    token_listesi_serbest(&liste);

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
