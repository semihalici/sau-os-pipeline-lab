/*
 * utils.c — Ortak zamanlama, kesilebilir uyuma ve metin ayrıştırma yardımcıları.
 */

#define _XOPEN_SOURCE 700

#include "utils.h"

#include <ctype.h>
#include <errno.h>
#include <limits.h>
#include <stdlib.h>
#include <string.h>

uint64_t zaman_ns(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts) != 0) {
        return 0;
    }
    return (uint64_t)ts.tv_sec * 1000000000ULL + (uint64_t)ts.tv_nsec;
}

double ns_to_ms(uint64_t ns) {
    return (double)ns / 1000000.0;
}

double ns_to_sn(uint64_t ns) {
    return (double)ns / 1000000000.0;
}

struct timespec zaman_gercek_ts_ekle_ms(unsigned int ek_ms) {
    struct timespec ts;
    clock_gettime(CLOCK_REALTIME, &ts);

    uint64_t toplam_ns = (uint64_t)ts.tv_nsec + (uint64_t)ek_ms * 1000000ULL;
    ts.tv_sec += (time_t)(toplam_ns / 1000000000ULL);
    ts.tv_nsec = (long)(toplam_ns % 1000000000ULL);
    return ts;
}

int guvenli_bekle_ms(unsigned int ms, const volatile sig_atomic_t *durdur_bayragi) {
    if (ms == 0) {
        return (durdur_bayragi != NULL && *durdur_bayragi) ? 1 : 0;
    }

    /*
     * Uzun uyuma aralıklarını (ör. 100 ms) 20 ms'lik parçalara ayırarak
     * t süresi dolduğunda iş parçacıklarının gecikmeden sonlanmasını sağlıyoruz.
     */
    const unsigned int dilim_ms = 20;
    unsigned int kalan_ms = ms;

    while (kalan_ms > 0) {
        if (durdur_bayragi != NULL && *durdur_bayragi) {
            return 1;
        }

        unsigned int bu_dilim = (kalan_ms > dilim_ms) ? dilim_ms : kalan_ms;
        struct timespec istek;
        struct timespec artan;
        istek.tv_sec = (time_t)(bu_dilim / 1000U);
        istek.tv_nsec = (long)((bu_dilim % 1000U) * 1000000U);

        while (nanosleep(&istek, &artan) == -1 && errno == EINTR) {
            if (durdur_bayragi != NULL && *durdur_bayragi) {
                return 1;
            }
            istek = artan;
        }
        kalan_ms -= bu_dilim;
    }

    return (durdur_bayragi != NULL && *durdur_bayragi) ? 1 : 0;
}

char *bosluk_kirp(char *metin) {
    if (metin == NULL) {
        return NULL;
    }

    while (*metin != '\0' && isspace((unsigned char)*metin)) {
        metin++;
    }

    size_t uzunluk = strlen(metin);
    while (uzunluk > 0 && isspace((unsigned char)metin[uzunluk - 1])) {
        metin[uzunluk - 1] = '\0';
        uzunluk--;
    }

    return metin;
}

void yorum_temizle(char *satir) {
    if (satir == NULL) {
        return;
    }

    char *konum = strstr(satir, "//");
    if (konum != NULL) {
        *konum = '\0';
    }
}

int tam_sayi_oku(const char *metin, int *cikti) {
    if (metin == NULL || *metin == '\0' || cikti == NULL) {
        return -1;
    }

    char *bitis = NULL;
    errno = 0;
    long deger = strtol(metin, &bitis, 10);

    if (errno == ERANGE || bitis == metin) {
        return -1;
    }

    /* Sayının ardından yalnızca boşluk varsa geçerli say */
    while (*bitis != '\0') {
        if (!isspace((unsigned char)*bitis)) {
            return -1;
        }
        bitis++;
    }

    if (deger < INT_MIN || deger > INT_MAX) {
        return -1;
    }

    *cikti = (int)deger;
    return 0;
}

uint32_t hizli_rastgele(uint32_t *durum) {
    uint32_t x = *durum;
    if (x == 0) {
        x = 2463534242U; /* xorshift32 sıfır durumunda kilitlenmesin */
    }
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *durum = x;
    return x;
}
