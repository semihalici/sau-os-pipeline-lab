/*
 * parser.h — Proje yapılandırma dosyası (.cfg) ayrıştırıcısı.
 *
 * Desteklenen sözdizimi (ödev şartnamesine birebir uyumlu):
 *   A[22]       -> A adlı paylaşılan tamponun kapasitesi
 *   B[12]       -> B adlı paylaşılan tamponun kapasitesi
 *   t:20        -> Simülasyon çalışma süresi (saniye)
 *   P1>A        -> P1 üreticisi A tamponuna veri üretir
 *   A>C1        -> C1 tüketicisi A tamponundan veri tüketir
 *   B>C3>A      -> C3 ara tüketicisi B'den tüketip A'ya üretir
 *   P1:2        -> P1 iş parçacığının çalışma aralığı (milisaniye)
 *   C1:2        -> C1 iş parçacığının işlem süresi (milisaniye)
 *   mod:kilitlenme -> (İsteğe bağlı) Deney 3 için yapay kilitlenme modu
 *   // ...      -> Satır içi veya tam satır açıklamalar
 */

#ifndef PARSER_H
#define PARSER_H

#include "common/utils.h"

/* İş parçacığı rolü */
typedef enum {
    ROL_URETICI      = 0, /* Yalnızca hedef tampona üretir (P1>A) */
    ROL_TUKETICI     = 1, /* Yalnızca kaynak tampondan tüketir (A>C1) */
    ROL_ARA_ISLEYICI = 2  /* Bir tampondan tüketip diğerine üretir (B>C3>A) */
} is_parcacigi_rol_t;

typedef struct {
    int  id;
    char ad[MAKS_AD_UZUNLUK];
    int  kapasite;
} tampon_tanimi_t;

typedef struct {
    int                id;
    char               ad[MAKS_AD_UZUNLUK];
    is_parcacigi_rol_t rol;
    int                giris_tampon_id; /* ROL_URETICI için -1 */
    int                cikis_tampon_id; /* ROL_TUKETICI için -1 */
    int                sure_ms;         /* Üretim aralığı veya tüketim işlem süresi */
    int                sure_tanimli;    /* Doğrulama için */
} is_parcacigi_tanimi_t;

typedef struct {
    tampon_tanimi_t       tamponlar[MAKS_TAMPON];
    int                   tampon_sayisi;
    is_parcacigi_tanimi_t is_parcaciklari[MAKS_IS_PARCACIGI];
    int                   is_parcacigi_sayisi;
    int                   calisma_suresi_sn;
    int                   kilitlenme_modu; /* 0: normal, 1: zıt kilit sırası (Deney 3) */
} yapilandirma_t;

/*
 * Yapılandırma dosyasını iki geçişli olarak ayrıştırır ve doğrular.
 * Hata durumunda stderr'e satır numaralı Türkçe açıklama yazar.
 */
int yapilandirma_yukle(const char *dosya_yolu, yapilandirma_t *cfg);

/* İsimle tampon veya iş parçacığı indeksini bulur; yoksa -1 döndürür */
int yapilandirma_tampon_bul(const yapilandirma_t *cfg, const char *ad);
int yapilandirma_ip_bul(const yapilandirma_t *cfg, const char *ad);

/* Okunan yapılandırmayı düzenli bir özet tablo halinde yazdırır */
void yapilandirma_yazdir(const yapilandirma_t *cfg);

#endif /* PARSER_H */
