/*
 * izleyici_log.c — Tamponlu ve iş parçacığı güvenli olay günlüğü gerçekleştirimi.
 */

#define _XOPEN_SOURCE 700

#include "izleyici_log.h"
#include "common/utils.h"

#include <stdarg.h>
#include <stdlib.h>

#define LOG_TAMPON_BOYUTU 65536

static const char *olay_etiketi(olay_turu_t tur) {
    switch (tur) {
        case OLAY_SISTEM:      return "SISTEM     ";
        case OLAY_URETIM:      return "URETIM     ";
        case OLAY_TUKETIM:     return "TUKETIM    ";
        case OLAY_KILIT_BEKLE: return "KILIT_BEKLE";
        case OLAY_KILIT_AL:    return "KILIT_AL   ";
        case OLAY_KILIT_BIRAK: return "KILIT_BIRAK";
        case OLAY_KILITLENME:  return "KILITLENME ";
        case OLAY_KURTARMA:    return "KURTARMA   ";
        case OLAY_BLOKE_UYARI: return "BLOKE_UYARI";
        default:               return "BILINMEYEN ";
    }
}

static int terminale_yazilmali_mi(log_seviyesi_t seviye, olay_turu_t tur) {
    if (seviye == LOG_DETAYLI) {
        return 1;
    }
    if (seviye == LOG_OZET) {
        return (tur == OLAY_SISTEM ||
                tur == OLAY_KILITLENME ||
                tur == OLAY_KURTARMA ||
                tur == OLAY_BLOKE_UYARI);
    }
    /* LOG_SESSIZ: yalnızca kilitlenme olayları */
    return (tur == OLAY_KILITLENME);
}

int log_baslat(izleyici_log_t *log, const char *dosya_yolu,
               log_seviyesi_t seviye, uint64_t baslangic_ns) {
    if (log == NULL) {
        return DURUM_HATA_ARG;
    }

    if (pthread_mutex_init(&log->yazma_kilidi, NULL) != 0) {
        return DURUM_HATA_SISTEM;
    }

    log->dosya = NULL;
    log->dosya_tamponu = NULL;
    log->baslangic_ns = baslangic_ns;
    log->terminal_seviyesi = seviye;
    log->yazilan_satir = 0;

    if (dosya_yolu != NULL && dosya_yolu[0] != '\0') {
        log->dosya = fopen(dosya_yolu, "w");
        if (log->dosya == NULL) {
            pthread_mutex_destroy(&log->yazma_kilidi);
            return DURUM_HATA_DOSYA;
        }
        /*
         * Yüksek yüklü deneylerde her satırda sistem çağrısı yapmamak için
         * 64 KB kullanıcı alanı tamponu atıyoruz.
         */
        log->dosya_tamponu = (char *)malloc(LOG_TAMPON_BOYUTU);
        if (log->dosya_tamponu != NULL) {
            setvbuf(log->dosya, log->dosya_tamponu, _IOFBF, LOG_TAMPON_BOYUTU);
        }
    }

    return DURUM_TAMAM;
}

void log_olay(izleyici_log_t *log, olay_turu_t tur, const char *bicim, ...) {
    if (log == NULL || bicim == NULL) {
        return;
    }

    int terminale = terminale_yazilmali_mi(log->terminal_seviyesi, tur);
    int dosyaya = (log->dosya != NULL);

    /* Hem terminal hem dosya kapalıysa biçimlendirme maliyetine girme */
    if (!terminale && !dosyaya) {
        return;
    }

    /*
     * Biçimlendirmeyi kilit dışında yerel tampona yaparak kilit tutma
     * süresini yalnızca yazım işlemiyle sınırlandırıyoruz.
     */
    char mesaj[384];
    va_list argumanlar;
    va_start(argumanlar, bicim);
    vsnprintf(mesaj, sizeof(mesaj), bicim, argumanlar);
    va_end(argumanlar);

    uint64_t simdi = zaman_ns();
    double gecen_sn = (simdi >= log->baslangic_ns)
                          ? ns_to_sn(simdi - log->baslangic_ns)
                          : 0.0;
    const char *etiket = olay_etiketi(tur);

    pthread_mutex_lock(&log->yazma_kilidi);

    if (dosyaya) {
        fprintf(log->dosya, "[+%7.3f sn] [%s] %s\n", gecen_sn, etiket, mesaj);
    }
    if (terminale) {
        fprintf(stdout, "[+%7.3f sn] [%s] %s\n", gecen_sn, etiket, mesaj);
        if (tur == OLAY_KILITLENME || tur == OLAY_SISTEM) {
            fflush(stdout);
        }
    }
    log->yazilan_satir++;

    pthread_mutex_unlock(&log->yazma_kilidi);
}

void log_kapat(izleyici_log_t *log) {
    if (log == NULL) {
        return;
    }

    pthread_mutex_lock(&log->yazma_kilidi);
    if (log->dosya != NULL) {
        fflush(log->dosya);
        fclose(log->dosya);
        log->dosya = NULL;
    }
    free(log->dosya_tamponu);
    log->dosya_tamponu = NULL;
    pthread_mutex_unlock(&log->yazma_kilidi);

    pthread_mutex_destroy(&log->yazma_kilidi);
}
