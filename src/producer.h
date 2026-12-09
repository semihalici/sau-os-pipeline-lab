/*
 * producer.h — Üretici (Producer) iş parçacığı arayüzü.
 *
 * Her üretici yapılandırmada belirtilen zaman aralığıyla tamsayı öğeler
 * üretir ve bağlı olduğu paylaşılan sınırlı tampona güvenli biçimde ekler.
 */

#ifndef PRODUCER_H
#define PRODUCER_H

#include "common/utils.h"
#include "gozcu_rag.h"
#include "izleyici_log.h"
#include "metrik.h"
#include "parser.h"
#include "ring_kanal.h"

typedef struct {
    const is_parcacigi_tanimi_t *tanim;
    ring_kanal_t                *hedef_kanal;
    ip_metrik_t                 *metrik;
    gozcu_rag_t                 *rag;
    izleyici_log_t              *log;
    const volatile sig_atomic_t *durdur_bayragi;
} uretici_baglami_t;

/* pthread_create giriş noktası */
void *uretici_calistir(void *arg);

#endif /* PRODUCER_H */
