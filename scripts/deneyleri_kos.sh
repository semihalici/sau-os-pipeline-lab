#!/bin/sh
# Tum resmi deneyleri (her biri t:60 sn) sirayla calistirip ciktilari outputs/ altina kaydeder.
set -eu

KOKU="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$KOKU"

mkdir -p outputs
rm -f outputs/deney_sonuclari.csv \
      outputs/ornek_terminal_cikti.txt \
      outputs/deney1_dusuk_yuk_ozet.txt \
      outputs/deney2_yuksek_yuk_ozet.txt \
      outputs/deney3_kilitlenme_ozet.txt \
      outputs/deney3b_kurtarmasiz_ozet.txt \
      outputs/deney4_darbogaz_ozet.txt \
      outputs/deney5_dongusel_ozet.txt

echo "[0/6] PDF ornek yapilandirma (2 sn detayli terminal ornegi)..."
./bin/pipeline_lab configs/ornek.cfg -t 2 -v -e "PDF Ornek Yapilandirma (2 sn)" > /tmp/sau_ornek_tam.txt
SATIR_ORNEK=$(wc -l < /tmp/sau_ornek_tam.txt | tr -d ' ')
{
    head -n 65 /tmp/sau_ornek_tam.txt
    echo "... [orta bolum kisaltildi — toplam ${SATIR_ORNEK} olay satiri uretildi] ..."
    tail -n 38 /tmp/sau_ornek_tam.txt
} > outputs/ornek_terminal_cikti.txt
rm -f /tmp/sau_ornek_tam.txt

echo "[1/6] Deney 1: Dusuk Yuk (60 sn)..."
./bin/pipeline_lab configs/deney1_dusuk_yuk.cfg \
    -c outputs/deney_sonuclari.csv \
    -e "Deney 1: Dusuk Yuk" > outputs/deney1_dusuk_yuk_ozet.txt

echo "[2/6] Deney 2: Yuksek Yuk (60 sn)..."
./bin/pipeline_lab configs/deney2_yuksek_yuk.cfg \
    -c outputs/deney_sonuclari.csv \
    -e "Deney 2: Yuksek Yuk" > outputs/deney2_yuksek_yuk_ozet.txt

echo "[3/6] Deney 3: Kilitlenme (60 sn, kurtarma acik)..."
./bin/pipeline_lab configs/deney3_kilitlenme.cfg \
    -c outputs/deney_sonuclari.csv \
    -e "Deney 3: Kilitlenme" > /tmp/sau_d3_tam.txt
SATIR_D3=$(wc -l < /tmp/sau_d3_tam.txt | tr -d ' ')
{
    head -n 50 /tmp/sau_d3_tam.txt
    echo "... [orta bolum kisaltildi — toplam ${SATIR_D3} satir] ..."
    tail -n 45 /tmp/sau_d3_tam.txt
} > outputs/deney3_kilitlenme_ozet.txt
rm -f /tmp/sau_d3_tam.txt

echo "[4/6] Deney 4: Darbogaz (60 sn)..."
./bin/pipeline_lab configs/deney4_darbogaz.cfg \
    -c outputs/deney_sonuclari.csv \
    -e "Deney 4: Darbogaz" > outputs/deney4_darbogaz_ozet.txt

echo "[5/6] Deney 5: Dongusel Bagimlilik (60 sn)..."
./bin/pipeline_lab configs/deney5_dongusel.cfg \
    -c outputs/deney_sonuclari.csv \
    -e "Deney 5: Dongusel Bagimlilik" > outputs/deney5_dongusel_ozet.txt

echo "[6/6] Ek Karsilastirma — Deney 3b: Kurtarmasiz Kilitlenme (10 sn)..."
./bin/pipeline_lab configs/deney3_kilitlenme.cfg -t 10 -r 0 \
    -e "Deney 3b: Kurtarmasiz Kilitlenme (10 sn)" > outputs/deney3b_kurtarmasiz_ozet.txt

echo "TUM DENEYLER BASARIYLA TAMAMLANDI!"
cat outputs/deney_sonuclari.csv
