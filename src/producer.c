/*
 * producer.c — Üretici iş parçacığı gerçekleştirimi.
 *
 * Üretilen tamsayılar (kimlik_tabani + sira_no) biçiminde kodlanır; böylece
 * log çıktılarında hangi öğenin hangi üreticiden çıkıp hangi tüketiciye
 * ulaştığı uçtan uca izlenebilir.
 */

#define _XOPEN_SOURCE 700

#include "producer.h"

void *uretici_calistir(void *arg) {
    uretici_baglami_t *b = (uretici_baglami_t *)arg;
    if (b == NULL || b->tanim == NULL || b->hedef_kanal == NULL) {
        return NULL;
    }

    const int tid = b->tanim->id;
    const char *ad = b->tanim->ad;
    const unsigned int aralik_ms = (unsigned int)b->tanim->sure_ms;
    const int kimlik_tabani = (tid + 1) * 100000;
    int sira_no = 1;

    while (!(*b->durdur_bayragi)) {
        /* Yapılandırılan üretim aralığı kadar kesilebilir uyku */
        if (guvenli_bekle_ms(aralik_ms, b->durdur_bayragi)) {
            break;
        }

        int oge = kimlik_tabani + sira_no;
        int durum = kanal_ekle(b->hedef_kanal, oge, tid, ad,
                               b->metrik, b->rag, b->log, b->durdur_bayragi);
        if (durum == DURUM_TAMAM) {
            if (b->metrik != NULL) {
                b->metrik->uretilen_oge++;
            }
            sira_no++;
        } else if (durum == DURUM_DURDURULDU) {
            break;
        }
    }

    rag_sonlandi(b->rag, tid);
    return NULL;
}
