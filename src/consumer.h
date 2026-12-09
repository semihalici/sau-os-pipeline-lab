/*
 * consumer.h — Tüketici (Consumer) ve Ara-İşleyici (Tüketici-Üretici)
 * iş parçacığı arayüzü.
 *
 * Desteklenen üç çalışma biçimi:
 *   1. Saf tüketici (A>C1): A tamponundan veri çeker, hesaplama süresince bekler.
 *   2. Ara işleyici - Normal mod (B>C3>A): B'den çeker, işler, A'ya ekler.
 *   3. Ara işleyici - Yapay Kilitlenme Modu (Deney 3): Kaynak tamponun kilidini
 *      bırakmadan hedef tamponun kilidini ister (A->B ve B->A zıt kilit sırası).
 */

#ifndef CONSUMER_H
#define CONSUMER_H

#include "common/utils.h"
#include "gozcu_rag.h"
#include "izleyici_log.h"
#include "metrik.h"
#include "parser.h"
#include "ring_kanal.h"

typedef struct {
    const is_parcacigi_tanimi_t *tanim;
    ring_kanal_t                *giris_kanal;
    ring_kanal_t                *cikis_kanal;     /* Saf tüketici için NULL */
    int                          kilitlenme_modu; /* 1 ise iki tampon kilidi zıt sırada tutulur */
    ip_metrik_t                 *metrik;
    gozcu_rag_t                 *rag;
    izleyici_log_t              *log;
    const volatile sig_atomic_t *durdur_bayragi;
} tuketici_baglami_t;

/* pthread_create giriş noktası */
void *tuketici_calistir(void *arg);

#endif /* CONSUMER_H */
