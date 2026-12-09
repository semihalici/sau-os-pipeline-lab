/*
 * gozcu_rag.h — Çift Katmanlı Kaynak Tahsis Grafiği (RAG) ve Bekleme Grafiği (WFG)
 * tabanlı gerçek zamanlı kilitlenme (deadlock) tespit ve kurtarma modülü.
 *
 * Katman 1 (Kilit Düzeyi): İş parçacıklarının tuttuğu ve beklediği tampon
 *   kilitlerinden Bekleme Grafiği (WFG) çıkarır; Grafik İndirgeme (Sink
 *   Peeling) ve Floyd Kaplumbağa-Tavşan yürüyüşüyle tam döngü yolunu bulur
 *   (örn. C1 --(Kilit:B)--> C3 --(Kilit:A)--> C1).
 * Katman 2 (Tampon Düzeyi): Tüm tüketicileri başka bir dolu tamponda bloke
 *   olmuş tamponlar arasındaki döngüsel kanal bağımlılıklarını tespit eder.
 *
 * Ek izleme: Uzun süre bloke kalan iş parçacıklarını (darboğaz/açlık) ve
 * kaynak çekişme yoğunluğunu periyodik olarak raporlar.
 */

#ifndef GOZCU_RAG_H
#define GOZCU_RAG_H

#include "common/utils.h"
#include "izleyici_log.h"
#include "metrik.h"
#include "parser.h"

#include <pthread.h>
#include <stdint.h>

typedef enum {
    IP_CALISIYOR            = 0,
    IP_KILIT_BEKLIYOR       = 1,
    IP_TAMPON_DOLU_BEKLIYOR = 2,
    IP_TAMPON_BOS_BEKLIYOR  = 3,
    IP_SONLANDI             = 4
} ip_calisma_durumu_t;

/* Tampon modülünden bağımsız çalışabilmek için geri çağırım (callback) türleri */
typedef void (*kaynak_uyandir_fn)(void *baglam, int kaynak_id);
typedef int  (*tampon_doluluk_fn)(void *baglam, int kaynak_id, int *kapasite_cikti);

typedef struct {
    pthread_mutex_t     graf_kilidi;
    pthread_t           gozcu_thread;
    int                 calisiyor;
    volatile sig_atomic_t gozcu_durdur;

    /* Kaynak (tampon kilidi) düğümleri */
    int                 kaynak_sayisi;
    char                kaynak_ad[MAKS_TAMPON][MAKS_AD_UZUNLUK];
    int                 kaynak_sahibi[MAKS_TAMPON];       /* -1: boşta, >=0: tid */
    unsigned long       kaynak_cekisme[MAKS_TAMPON];      /* Çekişme sayacı */

    /* İş parçacığı düğümleri */
    int                 ip_sayisi;
    char                ip_ad[MAKS_IS_PARCACIGI][MAKS_AD_UZUNLUK];
    ip_calisma_durumu_t ip_durum[MAKS_IS_PARCACIGI];
    int                 beklenen_kaynak[MAKS_IS_PARCACIGI];
    uint64_t            bekleme_baslangic_ns[MAKS_IS_PARCACIGI];
    uint64_t            son_uyari_ns[MAKS_IS_PARCACIGI];
    int                 kurban_istendi[MAKS_IS_PARCACIGI];
    int                 ip_giris_tampon[MAKS_IS_PARCACIGI];
    int                 ip_cikis_tampon[MAKS_IS_PARCACIGI];

    /* Döngü tekilleştirme (aynı kilitlenmeyi her taramada tekrar saymamak için) */
    int                 aktif_kilit_dongusu;
    uint64_t            son_kilit_dongu_imzasi;
    int                 aktif_tampon_dongusu;
    uint64_t            son_tampon_dongu_imzasi;
    unsigned int        kurban_donus_sayaci; /* Açlığı önlemek için dönen kurban seçici */

    /* Parametreler ve dış bağlamlar */
    unsigned int        tarama_araligi_ms;
    unsigned int        bloke_uyari_esigi_ms;
    int                 kurtarma_aktif;
    const volatile sig_atomic_t *genel_durdur;

    izleyici_log_t     *log;
    metrik_deposu_t    *metrik;
    kaynak_uyandir_fn   uyandir_cb;
    tampon_doluluk_fn   doluluk_cb;
    void               *cb_baglam;
} gozcu_rag_t;

/* Gözcü modülünü yapılandırmaya göre başlatır */
int gozcu_baslat(gozcu_rag_t *g, const yapilandirma_t *cfg,
                 izleyici_log_t *log, metrik_deposu_t *metrik,
                 int kurtarma_aktif, unsigned int tarama_ms,
                 const volatile sig_atomic_t *genel_durdur,
                 kaynak_uyandir_fn uyandir_cb,
                 tampon_doluluk_fn doluluk_cb,
                 void *cb_baglam);

/* Arka plan izleme iş parçacığını başlatır ve durdurur */
int  gozcu_izlemeyi_ac(gozcu_rag_t *g);
void gozcu_izlemeyi_kapat(gozcu_rag_t *g);
void gozcu_yok_et(gozcu_rag_t *g);

/* İş parçacıklarının RAG kenarlarını güncellemek için kullandığı O(1) arayüz */
void rag_kilit_bekle(gozcu_rag_t *g, int tid, int kaynak_id);
void rag_kilit_alindi(gozcu_rag_t *g, int tid, int kaynak_id);
void rag_kilit_birakildi(gozcu_rag_t *g, int tid, int kaynak_id);
void rag_tampon_bekle(gozcu_rag_t *g, int tid, int kaynak_id, int dolu_mu);
void rag_calisiyor(gozcu_rag_t *g, int tid);
void rag_sonlandi(gozcu_rag_t *g, int tid);

/* İş parçacığına kurtarma (kurban geri çekilmesi) emri verilip verilmediğini sorgular */
int  rag_kurban_kontrol_ve_temizle(gozcu_rag_t *g, int tid);

/*
 * Tek bir anlık kilitlenme taraması yürütür (birim testleri için de dışa açıktır).
 * Döngü tespit edildiyse tespit edilen yeni kilitlenme sayısını döndürür.
 */
int  gozcu_tek_tarama_yap(gozcu_rag_t *g);

#endif /* GOZCU_RAG_H */
