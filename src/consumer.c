/*
 * consumer.c — Tüketici ve zincirleme ara-işleyici (pipeline) iş parçacığı
 * gerçekleştirimi.
 */

#define _XOPEN_SOURCE 700

#include "consumer.h"

/*
 * Deney 3 (Yapay Kilitlenme) için iki tamponlu aktarım adımı:
 *   - A>C>B tipi iş parçacığı önce Kilit:A'yı alır, bırakmadan Kilit:B'yi ister.
 *   - B>C>A tipi iş parçacığı önce Kilit:B'yi alır, bırakmadan Kilit:A'yı ister.
 * Gözcü (gozcu_rag) WFG üzerinde döngüyü tespit edip kurban seçtiğinde,
 * kurban iş parçacığı elindeki ilk kilidi güvenle bırakıp kısa rastgele
 * geri çekilme (jitter backoff) sonrası yeniden dener.
 */
static void ara_isleyici_kilitlenme_dongusu(tuketici_baglami_t *b) {
    const int tid = b->tanim->id;
    const char *ad = b->tanim->ad;
    const unsigned int islem_ms = (unsigned int)b->tanim->sure_ms;
    uint32_t tohum = (uint32_t)(0xA5A51234U ^ (uint32_t)(tid + 7) * 747796405U);

    while (!(*b->durdur_bayragi)) {
        /* 1. Kaynak tampon kilidini al */
        int d1 = kanal_kilit_al(b->giris_kanal, tid, ad,
                                b->metrik, b->rag, b->log, b->durdur_bayragi);
        if (d1 == DURUM_DURDURULDU) {
            break;
        }
        if (d1 == DURUM_KURBAN_GERI_CEKIL) {
            if (b->metrik != NULL) {
                b->metrik->kurban_geri_cekilme++;
            }
            unsigned int geri_ms = 2U + (hizli_rastgele(&tohum) % 5U);
            guvenli_bekle_ms(geri_ms, b->durdur_bayragi);
            continue;
        }

        /*
         * Kritik bölge içi hesaplama penceresi: ilk tampon kilidi tutulurken
         * yapılan işlem, karşı yöndeki ara işleyicinin ikinci tampon kilidini
         * almasıyla gerçekçi AB-BA kilitlenme koşulunu oluşturur.
         */
        if (guvenli_bekle_ms(islem_ms, b->durdur_bayragi)) {
            kanal_kilit_birak(b->giris_kanal, tid, ad, b->rag, b->log);
            break;
        }

        /* 2. İlk kilidi bırakmadan hedef tampon kilidini iste */
        int d2 = kanal_kilit_al(b->cikis_kanal, tid, ad,
                                b->metrik, b->rag, b->log, b->durdur_bayragi);
        if (d2 == DURUM_DURDURULDU) {
            kanal_kilit_birak(b->giris_kanal, tid, ad, b->rag, b->log);
            break;
        }
        if (d2 == DURUM_KURBAN_GERI_CEKIL) {
            /* Kilitlenme kurtarma: tutulan ilk kilidi derhal bırak ve geri çekil */
            kanal_kilit_birak(b->giris_kanal, tid, ad, b->rag, b->log);
            if (b->metrik != NULL) {
                b->metrik->kurban_geri_cekilme++;
            }
            if (b->log != NULL) {
                log_olay(b->log, OLAY_KURTARMA,
                         "Is parcacigi %s, Kilit:%s kilidini birakarak kilitlenmeden geri cekildi",
                         ad, b->giris_kanal->ad);
            }
            unsigned int geri_ms = 2U + (hizli_rastgele(&tohum) % 6U);
            if (guvenli_bekle_ms(geri_ms, b->durdur_bayragi)) {
                break;
            }
            continue;
        }

        /* 3. Her iki kilit de alındı: atomik tüketim + üretim aktarımı dene */
        int oge = 0;
        int giris_doluluk = 0;
        int cikis_doluluk = 0;
        int aktarildi = 0;

        int kaynak_dolu_mu = kanal_anlik_doluluk(b->giris_kanal, NULL) > 0;
        int hedef_kap = 0;
        int hedef_adet = kanal_anlik_doluluk(b->cikis_kanal, &hedef_kap);

        if (kaynak_dolu_mu && hedef_adet < hedef_kap) {
            if (kanal_kilitli_cikar_dene(b->giris_kanal, &oge, &giris_doluluk)) {
                int islenmis = oge + 1;
                if (kanal_kilitli_ekle_dene(b->cikis_kanal, islenmis, &cikis_doluluk)) {
                    aktarildi = 1;
                    if (b->metrik != NULL) {
                        b->metrik->tuketilen_oge++;
                        b->metrik->uretilen_oge++;
                    }
                    if (b->log != NULL) {
                        log_olay(b->log, OLAY_TUKETIM,
                                 "Is parcacigi %s <- %s tamponundan oge=%d aldi (doluluk: %d/%d)",
                                 ad, b->giris_kanal->ad, oge, giris_doluluk,
                                 b->giris_kanal->kapasite);
                        log_olay(b->log, OLAY_URETIM,
                                 "Is parcacigi %s -> %s tamponuna oge=%d aktardi (doluluk: %d/%d)",
                                 ad, b->cikis_kanal->ad, islenmis, cikis_doluluk,
                                 b->cikis_kanal->kapasite);
                    }
                }
            }
        }

        /* Kilitleri alış sırasının tersine serbest bırak */
        kanal_kilit_birak(b->cikis_kanal, tid, ad, b->rag, b->log);
        kanal_kilit_birak(b->giris_kanal, tid, ad, b->rag, b->log);

        if (!aktarildi) {
            /* Kaynak boş veya hedef doluysa CPU yakmamak için kısa nefes payı */
            uint64_t bek_bas = zaman_ns();
            if (guvenli_bekle_ms(2, b->durdur_bayragi)) {
                break;
            }
            metrik_bekleme_kaydet(b->metrik, zaman_ns() - bek_bas, 0);
        }
    }
}

void *tuketici_calistir(void *arg) {
    tuketici_baglami_t *b = (tuketici_baglami_t *)arg;
    if (b == NULL || b->tanim == NULL || b->giris_kanal == NULL) {
        return NULL;
    }

    const int tid = b->tanim->id;
    const char *ad = b->tanim->ad;
    const unsigned int islem_ms = (unsigned int)b->tanim->sure_ms;

    /* Deney 3: Ara işleyiciler için zıt sıralı kilitlenme senaryosu */
    if (b->kilitlenme_modu &&
        b->tanim->rol == ROL_ARA_ISLEYICI &&
        b->cikis_kanal != NULL &&
        b->cikis_kanal != b->giris_kanal) {
        ara_isleyici_kilitlenme_dongusu(b);
        rag_sonlandi(b->rag, tid);
        return NULL;
    }

    /* Normal eşzamanlı çalışma döngüsü (Saf Tüketici veya Ara İşleyici) */
    while (!(*b->durdur_bayragi)) {
        int oge = 0;
        int durum = kanal_cikar(b->giris_kanal, &oge, tid, ad,
                                b->metrik, b->rag, b->log, b->durdur_bayragi);
        if (durum != DURUM_TAMAM) {
            break;
        }

        if (b->metrik != NULL) {
            b->metrik->tuketilen_oge++;
        }

        /* Alınan öğe üzerinde hesaplamayı simüle et (kilit dışındayken!) */
        if (guvenli_bekle_ms(islem_ms, b->durdur_bayragi)) {
            break;
        }

        /* Ara işleyici ise işlenen veriyi hedef tampona aktar */
        if (b->tanim->rol == ROL_ARA_ISLEYICI && b->cikis_kanal != NULL) {
            int islenmis_oge = oge + 1;
            int ekle_durum = kanal_ekle(b->cikis_kanal, islenmis_oge, tid, ad,
                                        b->metrik, b->rag, b->log, b->durdur_bayragi);
            if (ekle_durum == DURUM_TAMAM) {
                if (b->metrik != NULL) {
                    b->metrik->uretilen_oge++;
                }
            } else if (ekle_durum == DURUM_DURDURULDU) {
                break;
            }
        }
    }

    rag_sonlandi(b->rag, tid);
    return NULL;
}
