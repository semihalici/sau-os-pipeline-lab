#!/usr/bin/env python3
"""
rapor_uret.py — Gercek deney CSV verilerinden vektorel SVG diyagram/grafikler
iceren, HICBIR KAYNAK KODU BARINDIRMAYAN 6-10 sayfalik akademik teknik rapor
(docs/REPORT.pdf) uretir.

Kullanim:
    python3 scripts/rapor_uret.py
    python3 scripts/rapor_uret.py --uyeler "Semih Alici" "Uye 2" "Uye 3"
"""

import argparse
import csv
import html
import os
import subprocess
import sys
from pathlib import Path

CHROME_YOLU = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def tr_sayi(val, ondalik=2):
    """Ondalik ayracini Turkce virgul ve binlik ayracini nokta yapar."""
    s = f"{val:,.{ondalik}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def tr_tam(val):
    return f"{int(round(val)):,}".replace(",", ".")


def csv_yukle(csv_yolu):
    satirlar = []
    with open(csv_yolu, "r", encoding="utf-8") as fp:
        okuyucu = csv.DictReader(fp)
        for row in okuyucu:
            satirlar.append({
                "etiket": row["etiket"],
                "sure_sn": float(row["sure_sn"]),
                "ip_sayisi": int(row["ip_sayisi"]),
                "tampon_sayisi": int(row["tampon_sayisi"]),
                "toplam_uretim": int(row["toplam_uretim"]),
                "toplam_tuketim": int(row["toplam_tuketim"]),
                "uretim_verim_sn": float(row["uretim_verim_sn"]),
                "tuketim_verim_sn": float(row["tuketim_verim_sn"]),
                "ort_bekleme_ms": float(row["ort_bekleme_ms"]),
                "p50_bekleme_ms": float(row["p50_bekleme_ms"]),
                "p95_bekleme_ms": float(row["p95_bekleme_ms"]),
                "maks_bloke_ms": float(row["maks_bloke_ms"]),
                "ort_ip_bloke_sn": float(row["ort_ip_bloke_sn"]),
                "bloke_orani_yuzde": float(row["bloke_orani_yuzde"]),
                "kilit_bekleme_ort_ms": float(row["kilit_bekleme_ort_ms"]),
                "tampon_bekleme_ort_ms": float(row["tampon_bekleme_ort_ms"]),
                "cekisme_orani_yuzde": float(row["cekisme_orani_yuzde"]),
                "ort_tampon_doluluk_yuzde": float(row["ort_tampon_doluluk_yuzde"]),
                "cpu_yuzde": float(row["cpu_yuzde"]),
                "kilitlenme_toplam": int(row["kilitlenme_toplam"]),
                "kilitlenme_kilit": int(row["kilitlenme_kilit"]),
                "kilitlenme_tampon": int(row["kilitlenme_tampon"]),
                "kilitlenme_sikligi_sn": float(row["kilitlenme_sikligi_sn"]),
                "kurtarma_sayisi": int(row["kurtarma_sayisi"]),
                "bloke_uyari": int(row["bloke_uyari"]),
            })
    return satirlar


def svg_mimari_diyagram():
    """Sekil 1: Katmanli sistem mimarisi blok diyagrami (vektorel SVG)."""
    return """
<svg viewBox="0 0 760 285" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">
  <defs>
    <marker id="ok" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
    </marker>
    <marker id="ok-kirmizi" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#B91C1C"/>
    </marker>
    <marker id="ok-mavi" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1D5B79"/>
    </marker>
  </defs>

  <rect x="4" y="4" width="752" height="277" rx="10" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.2"/>

  <!-- Sol: Yapilandirma & Orkestrator -->
  <rect x="20" y="22" width="142" height="62" rx="7" fill="#0F2C59"/>
  <text x="91" y="45" text-anchor="middle" fill="#FFFFFF" font-size="11.5" font-weight="700">Yapılandırma Dosyası</text>
  <text x="91" y="61" text-anchor="middle" fill="#CBD5E1" font-size="9.5">A[n], B[m], t:60</text>
  <text x="91" y="74" text-anchor="middle" fill="#CBD5E1" font-size="9.5">P&gt;A, A&gt;C, B&gt;C&gt;A</text>

  <rect x="20" y="108" width="142" height="68" rx="7" fill="#1D5B79"/>
  <text x="91" y="131" text-anchor="middle" fill="#FFFFFF" font-size="11.5" font-weight="700">İki Geçişli Ayrıştırıcı</text>
  <text x="91" y="147" text-anchor="middle" fill="#E0F2FE" font-size="9.5">Yorum temizleme, sözdizimi</text>
  <text x="91" y="160" text-anchor="middle" fill="#E0F2FE" font-size="9.5">ve en az 3 iş parçacığı kuralı</text>

  <rect x="20" y="200" width="142" height="64" rx="7" fill="#E2E8F0" stroke="#64748B" stroke-width="1.2"/>
  <text x="91" y="222" text-anchor="middle" fill="#0F172A" font-size="11" font-weight="700">Ana Orkestratör</text>
  <text x="91" y="238" text-anchor="middle" fill="#334155" font-size="9.5">Yaşam döngüsü, SIGINT,</text>
  <text x="91" y="251" text-anchor="middle" fill="#334155" font-size="9.5">süre bitimi &amp; temiz kapanış</text>

  <line x1="91" y1="84" x2="91" y2="106" stroke="#334155" stroke-width="1.6" marker-end="url(#ok)"/>
  <line x1="91" y1="176" x2="91" y2="198" stroke="#334155" stroke-width="1.6" marker-end="url(#ok)"/>

  <!-- Orta: Eszamanli Veri Hatti -->
  <rect x="184" y="22" width="356" height="172" rx="8" fill="#FFFFFF" stroke="#94A3B8" stroke-dasharray="4 3" stroke-width="1.2"/>
  <text x="362" y="39" text-anchor="middle" fill="#0F2C59" font-size="11" font-weight="700">Eşzamanlı Veri Hattı (POSIX İş Parçacıkları)</text>

  <!-- Ureticiler -->
  <rect x="198" y="54" width="84" height="50" rx="6" fill="#DBEAFE" stroke="#2563EB" stroke-width="1.2"/>
  <text x="240" y="75" text-anchor="middle" fill="#1E3A8A" font-size="10.5" font-weight="700">Üreticiler</text>
  <text x="240" y="90" text-anchor="middle" fill="#1E40AF" font-size="9">P1, P2, ..., Pn</text>

  <!-- Dairesel Tamponlar -->
  <rect x="304" y="50" width="118" height="58" rx="6" fill="#FEF3C7" stroke="#D97706" stroke-width="1.4"/>
  <text x="363" y="69" text-anchor="middle" fill="#92400E" font-size="10.2" font-weight="700">Dairesel Tampon</text>
  <text x="363" y="83" text-anchor="middle" fill="#B45309" font-size="8.8">A[N], B[M], ...</text>
  <text x="363" y="96" text-anchor="middle" fill="#78350F" font-size="7.9">İzlenen Kilit + Koşul Değ.</text>

  <!-- Tuketiciler -->
  <rect x="448" y="54" width="80" height="50" rx="6" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.2"/>
  <text x="488" y="75" text-anchor="middle" fill="#14532D" font-size="10.5" font-weight="700">Tüketiciler</text>
  <text x="488" y="90" text-anchor="middle" fill="#166534" font-size="9">C1, C2, ..., Cm</text>

  <!-- Ara Isleyiciler -->
  <rect x="278" y="132" width="170" height="48" rx="6" fill="#EDE9FE" stroke="#7C3AED" stroke-width="1.3"/>
  <text x="363" y="152" text-anchor="middle" fill="#4C1D95" font-size="10.5" font-weight="700">Ara-İşleyiciler (B&gt;C&gt;A / A&gt;C&gt;B)</text>
  <text x="363" y="167" text-anchor="middle" fill="#5B21B6" font-size="9">Normal veya Zıt Kilit Sırası Modu</text>

  <line x1="282" y1="79" x2="302" y2="79" stroke="#334155" stroke-width="1.6" marker-end="url(#ok)"/>
  <line x1="422" y1="79" x2="446" y2="79" stroke="#334155" stroke-width="1.6" marker-end="url(#ok)"/>
  <path d="M 340 108 L 340 130" stroke="#7C3AED" stroke-width="1.5" marker-end="url(#ok)"/>
  <path d="M 386 132 L 386 110" stroke="#7C3AED" stroke-width="1.5" marker-end="url(#ok)"/>

  <!-- Alt Orta: Log & Telemetri -->
  <rect x="184" y="210" width="170" height="54" rx="7" fill="#F1F5F9" stroke="#475569" stroke-width="1.2"/>
  <text x="269" y="232" text-anchor="middle" fill="#0F172A" font-size="10.5" font-weight="700">Tamponlu Olay Günlüğü</text>
  <text x="269" y="247" text-anchor="middle" fill="#475569" font-size="9">64 KB dosya tamponu + kilitli yazım</text>

  <rect x="370" y="210" width="170" height="54" rx="7" fill="#F1F5F9" stroke="#475569" stroke-width="1.2"/>
  <text x="455" y="232" text-anchor="middle" fill="#0F172A" font-size="10.5" font-weight="700">Telemetri &amp; Rezervuar</text>
  <text x="455" y="247" text-anchor="middle" fill="#475569" font-size="9">p50/p95 bekleme, CPU, CSV çıktısı</text>

  <!-- Sag: Gozcu RAG/WFG -->
  <rect x="562" y="22" width="180" height="242" rx="8" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.4"/>
  <text x="652" y="45" text-anchor="middle" fill="#991B1B" font-size="11.5" font-weight="700">Çift Katmanlı Gözcü</text>
  <text x="652" y="60" text-anchor="middle" fill="#B91C1C" font-size="9.5">(Bağımsız İzleme Parçacığı)</text>

  <rect x="576" y="74" width="152" height="46" rx="5" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="1"/>
  <text x="652" y="93" text-anchor="middle" fill="#7F1D1D" font-size="9.5" font-weight="700">Katman 1: Kilit WFG</text>
  <text x="652" y="108" text-anchor="middle" fill="#991B1B" font-size="8.5">3-Renkli DFS ile AB-BA / N-Döngü</text>

  <rect x="576" y="130" width="152" height="46" rx="5" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="1"/>
  <text x="652" y="149" text-anchor="middle" fill="#7F1D1D" font-size="9.5" font-weight="700">Katman 2: Kanal Döngüsü</text>
  <text x="652" y="164" text-anchor="middle" fill="#991B1B" font-size="8.5">Tampon doluluk bağımlılık grafiği</text>

  <rect x="576" y="186" width="152" height="62" rx="5" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="1"/>
  <text x="652" y="205" text-anchor="middle" fill="#7F1D1D" font-size="9.5" font-weight="700">Kurtarma &amp; Darboğaz</text>
  <text x="652" y="220" text-anchor="middle" fill="#991B1B" font-size="8.5">Dönen kurban seçimi (geri çekilme)</text>
  <text x="652" y="234" text-anchor="middle" fill="#991B1B" font-size="8.5">Uzun bloke &amp; kaynak çekişme uyarısı</text>

  <!-- Baglanti oklari -->
  <line x1="162" y1="232" x2="182" y2="232" stroke="#1D5B79" stroke-width="1.5" marker-end="url(#ok-mavi)"/>
  <line x1="540" y1="90" x2="560" y2="90" stroke="#1D5B79" stroke-width="1.6" marker-end="url(#ok-mavi)"/>
  <line x1="562" y1="158" x2="542" y2="158" stroke="#B91C1C" stroke-width="1.6" stroke-dasharray="4 2" marker-end="url(#ok-kirmizi)"/>
  <line x1="362" y1="194" x2="290" y2="208" stroke="#334155" stroke-width="1.3" marker-end="url(#ok)"/>
  <line x1="395" y1="194" x2="445" y2="208" stroke="#334155" stroke-width="1.3" marker-end="url(#ok)"/>
</svg>
"""


def svg_senkronizasyon_diyagram():
    """Sekil 2: Izlenebilir kilit hiyerarsisi ve kosul degiskeni durum gecisi."""
    return """
<svg viewBox="0 0 760 225" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">
  <defs>
    <marker id="ok2" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1E293B"/>
    </marker>
    <marker id="ok2-red" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#B91C1C"/>
    </marker>
  </defs>
  <rect x="4" y="4" width="752" height="217" rx="10" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.2"/>

  <!-- Durum kutulari -->
  <rect x="22" y="76" width="110" height="52" rx="22" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.5"/>
  <text x="77" y="99" text-anchor="middle" fill="#0C4A6E" font-size="10.5" font-weight="700">ÇALIŞIYOR</text>
  <text x="77" y="114" text-anchor="middle" fill="#0369A1" font-size="8.8">Üretim / Hesaplama</text>

  <rect x="176" y="24" width="146" height="54" rx="8" fill="#FEF3C7" stroke="#D97706" stroke-width="1.5"/>
  <text x="249" y="46" text-anchor="middle" fill="#92400E" font-size="10.5" font-weight="700">KİLİT BEKLİYOR</text>
  <text x="249" y="61" text-anchor="middle" fill="#B45309" font-size="8.8">RAG: T → Kilit:X kenarı</text>

  <rect x="372" y="76" width="144" height="54" rx="8" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.6"/>
  <text x="444" y="98" text-anchor="middle" fill="#14532D" font-size="10.5" font-weight="700">KRİTİK BÖLGE</text>
  <text x="444" y="113" text-anchor="middle" fill="#166534" font-size="8.8">RAG: Kilit:X → T (Sahip)</text>

  <rect x="176" y="142" width="146" height="54" rx="8" fill="#EDE9FE" stroke="#7C3AED" stroke-width="1.5"/>
  <text x="249" y="164" text-anchor="middle" fill="#4C1D95" font-size="10.5" font-weight="700">TAMPON BEKLİYOR</text>
  <text x="249" y="179" text-anchor="middle" fill="#5B21B6" font-size="8.8">Dolu/Boş Koşul Değişkeni</text>

  <rect x="576" y="24" width="160" height="54" rx="8" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.5"/>
  <text x="656" y="46" text-anchor="middle" fill="#991B1B" font-size="10.5" font-weight="700">KURBAN GERİ ÇEKİLME</text>
  <text x="656" y="61" text-anchor="middle" fill="#B91C1C" font-size="8.8">İlk kilit bırakılır + kısa bekleme</text>

  <rect x="576" y="142" width="160" height="54" rx="8" fill="#F1F5F9" stroke="#475569" stroke-width="1.4"/>
  <text x="656" y="164" text-anchor="middle" fill="#0F172A" font-size="10.5" font-weight="700">KİLİDİ BIRAK &amp; UYANDIR</text>
  <text x="656" y="179" text-anchor="middle" fill="#334155" font-size="8.8">Kuyruk/kilit koşulu sinyallenir</text>

  <!-- Gecis oklari -->
  <path d="M 110 76 L 174 52" stroke="#1E293B" stroke-width="1.5" marker-end="url(#ok2)"/>
  <text x="122" y="48" fill="#334155" font-size="8.2">Kilit doluysa</text>

  <path d="M 132 102 L 370 102" stroke="#1E293B" stroke-width="1.5" marker-end="url(#ok2)"/>
  <text x="251" y="96" text-anchor="middle" fill="#166534" font-size="8.2" font-weight="600">Kilit boştaysa doğrudan al</text>

  <path d="M 322 52 L 392 76" stroke="#1E293B" stroke-width="1.5" marker-end="url(#ok2)"/>
  <text x="366" y="53" fill="#334155" font-size="8.2">Serbest kaldı</text>

  <path d="M 322 44 L 574 44" stroke="#B91C1C" stroke-width="1.5" stroke-dasharray="4 2" marker-end="url(#ok2-red)"/>
  <text x="448" y="37" text-anchor="middle" fill="#991B1B" font-size="8.2" font-weight="600">Gözcü WFG döngüsü buldu (Kurban)</text>

  <path d="M 412 130 L 324 162" stroke="#1E293B" stroke-width="1.5" marker-end="url(#ok2)"/>
  <text x="394" y="158" fill="#5B21B6" font-size="8.2">Tampon dolu/boş</text>
  <text x="394" y="169" fill="#5B21B6" font-size="8.2">(kilidi atomik bırak)</text>

  <path d="M 176 168 L 100 130" stroke="#1E293B" stroke-width="1.5" marker-end="url(#ok2)"/>
  <text x="112" y="166" fill="#334155" font-size="8.2">Sinyal geldi</text>

  <path d="M 516 116 L 574 156" stroke="#1E293B" stroke-width="1.5" marker-end="url(#ok2)"/>
  <text x="562" y="128" fill="#166534" font-size="8.2">Ekle/Çıkar</text>

  <path d="M 656 196 L 656 210 L 77 210 L 77 130" fill="none" stroke="#475569" stroke-width="1.4" marker-end="url(#ok2)"/>
  <text x="366" y="206" text-anchor="middle" fill="#475569" font-size="8.2">İşlem tamamlandı / sonraki döngü</text>
</svg>
"""


def svg_rag_wfg_diyagram():
    """Sekil 3: Cift katmanli RAG -> WFG donusumu ve AB-BA dongusu."""
    return """
<svg viewBox="0 0 760 235" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">
  <defs>
    <marker id="ok3-mavi" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1D5B79"/>
    </marker>
    <marker id="ok3-kirmizi" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#DC2626"/>
    </marker>
  </defs>
  <rect x="4" y="4" width="752" height="227" rx="10" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.2"/>

  <!-- Sol Panel: RAG -->
  <rect x="18" y="18" width="248" height="198" rx="8" fill="#FFFFFF" stroke="#CBD5E1"/>
  <text x="142" y="38" text-anchor="middle" fill="#0F2C59" font-size="11" font-weight="700">1. Kaynak Tahsis Grafiği (RAG)</text>

  <circle cx="72" cy="96" r="24" fill="#DBEAFE" stroke="#2563EB" stroke-width="1.6"/>
  <text x="72" y="100" text-anchor="middle" fill="#1E3A8A" font-size="11" font-weight="700">C1</text>

  <circle cx="212" cy="96" r="24" fill="#DBEAFE" stroke="#2563EB" stroke-width="1.6"/>
  <text x="212" y="100" text-anchor="middle" fill="#1E3A8A" font-size="11" font-weight="700">C3</text>

  <rect x="112" y="52" width="60" height="30" rx="4" fill="#FEF3C7" stroke="#D97706" stroke-width="1.5"/>
  <text x="142" y="71" text-anchor="middle" fill="#92400E" font-size="9.5" font-weight="700">Kilit:A</text>

  <rect x="112" y="128" width="60" height="30" rx="4" fill="#FEF3C7" stroke="#D97706" stroke-width="1.5"/>
  <text x="142" y="147" text-anchor="middle" fill="#92400E" font-size="9.5" font-weight="700">Kilit:B</text>

  <!-- Tahsis kenarlari (R -> T) mavi -->
  <line x1="112" y1="68" x2="94" y2="82" stroke="#1D5B79" stroke-width="1.8" marker-end="url(#ok3-mavi)"/>
  <line x1="172" y1="142" x2="192" y2="116" stroke="#1D5B79" stroke-width="1.8" marker-end="url(#ok3-mavi)"/>
  <!-- Istek kenarlari (T -> R) kirmizi kesikli -->
  <line x1="92" y1="114" x2="112" y2="136" stroke="#DC2626" stroke-width="1.8" stroke-dasharray="4 2" marker-end="url(#ok3-kirmizi)"/>
  <line x1="192" y1="80" x2="173" y2="69" stroke="#DC2626" stroke-width="1.8" stroke-dasharray="4 2" marker-end="url(#ok3-kirmizi)"/>

  <text x="142" y="184" text-anchor="middle" fill="#1D5B79" font-size="8.8">Düz ok: Tahsis (R → T)</text>
  <text x="142" y="198" text-anchor="middle" fill="#DC2626" font-size="8.8">Kesikli ok: Bekleyen İstek (T → R)</text>

  <!-- Orta Panel: WFG + 3-Renkli DFS -->
  <rect x="280" y="18" width="222" height="198" rx="8" fill="#FEF2F2" stroke="#FCA5A5"/>
  <text x="391" y="38" text-anchor="middle" fill="#991B1B" font-size="11" font-weight="700">2. Bekleme Grafiği (WFG)</text>

  <circle cx="332" cy="112" r="24" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.8"/>
  <text x="332" y="116" text-anchor="middle" fill="#991B1B" font-size="11" font-weight="700">C1</text>

  <circle cx="450" cy="112" r="24" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.8"/>
  <text x="450" y="116" text-anchor="middle" fill="#991B1B" font-size="11" font-weight="700">C3</text>

  <path d="M 354 100 Q 391 72 428 100" fill="none" stroke="#DC2626" stroke-width="2" marker-end="url(#ok3-kirmizi)"/>
  <text x="391" y="80" text-anchor="middle" fill="#991B1B" font-size="8.8" font-weight="700">Kilit:B bekliyor</text>

  <path d="M 428 124 Q 391 152 354 124" fill="none" stroke="#DC2626" stroke-width="2" marker-end="url(#ok3-kirmizi)"/>
  <text x="391" y="156" text-anchor="middle" fill="#991B1B" font-size="8.8" font-weight="700">Kilit:A bekliyor</text>

  <text x="391" y="184" text-anchor="middle" fill="#7F1D1D" font-size="8.8" font-weight="600">3-Renkli DFS: GRİ düğüme geri kenar</text>
  <text x="391" y="198" text-anchor="middle" fill="#7F1D1D" font-size="8.8">FNV-1a imza ile çift sayım önlenir</text>

  <!-- Sag Panel: Katman 2 Kanal Dongusu -->
  <rect x="516" y="18" width="226" height="198" rx="8" fill="#FFFFFF" stroke="#CBD5E1"/>
  <text x="629" y="38" text-anchor="middle" fill="#0F2C59" font-size="11" font-weight="700">3. Katman 2: Tampon Döngüsü</text>

  <rect x="536" y="86" width="66" height="44" rx="6" fill="#EDE9FE" stroke="#7C3AED" stroke-width="1.6"/>
  <text x="569" y="105" text-anchor="middle" fill="#4C1D95" font-size="10.5" font-weight="700">A [DOLU]</text>
  <text x="569" y="119" text-anchor="middle" fill="#5B21B6" font-size="8.5">5 / 5 öğe</text>

  <rect x="656" y="86" width="66" height="44" rx="6" fill="#EDE9FE" stroke="#7C3AED" stroke-width="1.6"/>
  <text x="689" y="105" text-anchor="middle" fill="#4C1D95" font-size="10.5" font-weight="700">B [DOLU]</text>
  <text x="689" y="119" text-anchor="middle" fill="#5B21B6" font-size="8.5">5 / 5 öğe</text>

  <path d="M 602 96 Q 629 74 654 96" fill="none" stroke="#7C3AED" stroke-width="1.8" marker-end="url(#ok3-kirmizi)"/>
  <text x="629" y="79" text-anchor="middle" fill="#5B21B6" font-size="8.2">A&gt;C&gt;B bloke</text>

  <path d="M 656 120 Q 629 142 604 120" fill="none" stroke="#7C3AED" stroke-width="1.8" marker-end="url(#ok3-kirmizi)"/>
  <text x="629" y="144" text-anchor="middle" fill="#5B21B6" font-size="8.2">B&gt;C&gt;A bloke</text>

  <text x="629" y="176" text-anchor="middle" fill="#334155" font-size="8.6">Aktif boşaltıcı yoksa (dolu döngüsü)</text>
  <text x="629" y="190" text-anchor="middle" fill="#334155" font-size="8.6">Tampon-Düzeyi Kilitlenme bildirilir;</text>
  <text x="629" y="204" text-anchor="middle" fill="#0F766E" font-size="8.6" font-weight="600">boş bekleme = darboğaz (0 yanlış pozitif)</text>
</svg>
"""


def svg_verim_ve_cekisme(veriler):
    """Sekil 4: 5 deneyin Verim (oge/sn) ve Kilit Cekisme Orani (%) yan yana grafikleri."""
    kisa = ["D1: Düşük", "D2: Yüksek", "D3: Kilitl.", "D4: Darboğaz", "D5: Döngüsel"]
    renkler = ["#2563EB", "#0F766E", "#DC2626", "#D97706", "#7C3AED"]

    # Sol grafik: Verim (0 .. 950 oge/sn)
    w, h = 760, 245
    maks_v = max(d["uretim_verim_sn"] for d in veriler) * 1.15
    if maks_v < 100:
        maks_v = 100

    parcalar = [f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    parcalar.append(f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="9" fill="#FFFFFF" stroke="#CBD5E1"/>')

    # Sol panel baslik
    parcalar.append('<text x="195" y="24" text-anchor="middle" fill="#0F2C59" font-size="11.5" font-weight="700">A) Verim / Throughput (Üretim Öğe / sn)</text>')
    # Yatay eksen cizgileri (sol)
    sol_x0, sol_y0, sol_w, sol_h = 48, 42, 315, 152
    for tick in [0, 200, 400, 600, 800]:
        y = sol_y0 + sol_h - (tick / maks_v) * sol_h
        parcalar.append(f'<line x1="{sol_x0}" y1="{y:.1f}" x2="{sol_x0+sol_w}" y2="{y:.1f}" stroke="#E2E8F0" stroke-width="1"/>')
        parcalar.append(f'<text x="{sol_x0-6}" y="{y+3.5:.1f}" text-anchor="end" fill="#64748B" font-size="8.5">{tick}</text>')
    parcalar.append(f'<line x1="{sol_x0}" y1="{sol_y0+sol_h}" x2="{sol_x0+sol_w}" y2="{sol_y0+sol_h}" stroke="#475569" stroke-width="1.2"/>')

    bar_w = 40
    adim = sol_w / 5.0
    for i, d in enumerate(veriler):
        val = d["uretim_verim_sn"]
        bh = max(3.0, (val / maks_v) * sol_h)
        bx = sol_x0 + i * adim + (adim - bar_w) / 2.0
        by = sol_y0 + sol_h - bh
        parcalar.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{bh:.1f}" rx="4" fill="{renkler[i]}"/>')
        parcalar.append(f'<text x="{bx+bar_w/2:.1f}" y="{by-5:.1f}" text-anchor="middle" fill="#0F172A" font-size="9" font-weight="700">{tr_sayi(val,1)}</text>')
        parcalar.append(f'<text x="{bx+bar_w/2:.1f}" y="{sol_y0+sol_h+15}" text-anchor="middle" fill="#334155" font-size="8.8" font-weight="600">{kisa[i]}</text>')

    # Ayirici dikey cizgi
    parcalar.append('<line x1="382" y1="18" x2="382" y2="225" stroke="#E2E8F0" stroke-width="1.2"/>')

    # Sag panel: Kilit Cekisme Orani (%) ve Tampon Doluluk (%)
    parcalar.append('<text x="572" y="24" text-anchor="middle" fill="#0F2C59" font-size="11.5" font-weight="700">B) Kilit Çekişme Oranı (%) ve Tampon Doluluğu (%)</text>')
    sag_x0, sag_y0, sag_w, sag_h = 424, 42, 315, 152
    for tick in [0, 25, 50, 75, 100]:
        y = sag_y0 + sag_h - (tick / 100.0) * sag_h
        parcalar.append(f'<line x1="{sag_x0}" y1="{y:.1f}" x2="{sag_x0+sag_w}" y2="{y:.1f}" stroke="#E2E8F0" stroke-width="1"/>')
        parcalar.append(f'<text x="{sag_x0-6}" y="{y+3.5:.1f}" text-anchor="end" fill="#64748B" font-size="8.5">%{tick}</text>')
    parcalar.append(f'<line x1="{sag_x0}" y1="{sag_y0+sag_h}" x2="{sag_x0+sag_w}" y2="{sag_y0+sag_h}" stroke="#475569" stroke-width="1.2"/>')

    adim2 = sag_w / 5.0
    bw2 = 19
    for i, d in enumerate(veriler):
        cx = sag_x0 + i * adim2 + adim2 / 2.0
        v_cek = d["cekisme_orani_yuzde"]
        v_dol = d["ort_tampon_doluluk_yuzde"]
        h_cek = max(2.5, (v_cek / 100.0) * sag_h)
        h_dol = max(2.5, (v_dol / 100.0) * sag_h)
        parcalar.append(f'<rect x="{cx-bw2-1.5:.1f}" y="{sag_y0+sag_h-h_cek:.1f}" width="{bw2}" height="{h_cek:.1f}" rx="3" fill="#DC2626"/>')
        parcalar.append(f'<rect x="{cx+1.5:.1f}" y="{sag_y0+sag_h-h_dol:.1f}" width="{bw2}" height="{h_dol:.1f}" rx="3" fill="#1D5B79"/>')
        parcalar.append(f'<text x="{cx-bw2/2-1.5:.1f}" y="{sag_y0+sag_h-h_cek-4:.1f}" text-anchor="middle" fill="#991B1B" font-size="7.8" font-weight="700">{tr_sayi(v_cek,1)}</text>')
        parcalar.append(f'<text x="{cx+bw2/2+1.5:.1f}" y="{sag_y0+sag_h-h_dol-4:.1f}" text-anchor="middle" fill="#0F2C59" font-size="7.8" font-weight="700">{tr_sayi(v_dol,1)}</text>')
        parcalar.append(f'<text x="{cx:.1f}" y="{sag_y0+sag_h+15}" text-anchor="middle" fill="#334155" font-size="8.8" font-weight="600">{kisa[i]}</text>')

    # Lejant
    parcalar.append('<rect x="468" y="218" width="10" height="10" rx="2" fill="#DC2626"/>')
    parcalar.append('<text x="483" y="227" fill="#334155" font-size="8.8">Kilit Çekişmesi (%)</text>')
    parcalar.append('<rect x="598" y="218" width="10" height="10" rx="2" fill="#1D5B79"/>')
    parcalar.append('<text x="613" y="227" fill="#334155" font-size="8.8">Ort. Tampon Doluluğu (%)</text>')
    parcalar.append('</svg>')
    return "\n".join(parcalar)


def svg_bekleme_ve_bloke(veriler):
    """Sekil 5: Ortalama & p95 Bekleme Sureleri (ms) + Is Parcacigi Bloke Orani (%)."""
    kisa = ["D1: Düşük", "D2: Yüksek", "D3: Kilitl.", "D4: Darboğaz", "D5: Döngüsel"]
    w, h = 760, 245

    parcalar = [f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    parcalar.append(f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="9" fill="#FFFFFF" stroke="#CBD5E1"/>')

    # Sol: Ortalama ve p95 Bekleme (ms) — lineer eksen 0..800 ms
    parcalar.append('<text x="195" y="24" text-anchor="middle" fill="#0F2C59" font-size="11.5" font-weight="700">A) Ortalama ve p95 Bekleme Süresi (ms)</text>')
    sx0, sy0, sw, sh = 48, 42, 315, 150
    maks_ms = max(d["p95_bekleme_ms"] for d in veriler) * 1.12
    for tick in [0, 200, 400, 600, 800]:
        if tick > maks_ms:
            continue
        y = sy0 + sh - (tick / maks_ms) * sh
        parcalar.append(f'<line x1="{sx0}" y1="{y:.1f}" x2="{sx0+sw}" y2="{y:.1f}" stroke="#E2E8F0" stroke-width="1"/>')
        parcalar.append(f'<text x="{sx0-6}" y="{y+3.5:.1f}" text-anchor="end" fill="#64748B" font-size="8.5">{tick}</text>')
    parcalar.append(f'<line x1="{sx0}" y1="{sy0+sh}" x2="{sx0+sw}" y2="{sy0+sh}" stroke="#475569" stroke-width="1.2"/>')

    adim = sw / 5.0
    bw = 19
    for i, d in enumerate(veriler):
        cx = sx0 + i * adim + adim / 2.0
        v_ort = d["ort_bekleme_ms"]
        v_p95 = d["p95_bekleme_ms"]
        h_ort = max(2.5, (v_ort / maks_ms) * sh)
        h_p95 = max(2.5, (v_p95 / maks_ms) * sh)
        parcalar.append(f'<rect x="{cx-bw-1.5:.1f}" y="{sy0+sh-h_ort:.1f}" width="{bw}" height="{h_ort:.1f}" rx="3" fill="#2563EB"/>')
        parcalar.append(f'<rect x="{cx+1.5:.1f}" y="{sy0+sh-h_p95:.1f}" width="{bw}" height="{h_p95:.1f}" rx="3" fill="#F59E0B"/>')
        lbl_ort = tr_sayi(v_ort, 1) if v_ort >= 1 else tr_sayi(v_ort, 2)
        lbl_p95 = tr_sayi(v_p95, 0) if v_p95 >= 10 else tr_sayi(v_p95, 1)
        parcalar.append(f'<text x="{cx-bw/2-1.5:.1f}" y="{sy0+sh-h_ort-4:.1f}" text-anchor="middle" fill="#1E3A8A" font-size="7.6" font-weight="700">{lbl_ort}</text>')
        parcalar.append(f'<text x="{cx+bw/2+1.5:.1f}" y="{sy0+sh-h_p95-4:.1f}" text-anchor="middle" fill="#92400E" font-size="7.6" font-weight="700">{lbl_p95}</text>')
        parcalar.append(f'<text x="{cx:.1f}" y="{sy0+sh+15}" text-anchor="middle" fill="#334155" font-size="8.8" font-weight="600">{kisa[i]}</text>')

    parcalar.append('<rect x="82" y="218" width="10" height="10" rx="2" fill="#2563EB"/>')
    parcalar.append('<text x="97" y="227" fill="#334155" font-size="8.8">Ortalama Bekleme (ms)</text>')
    parcalar.append('<rect x="228" y="218" width="10" height="10" rx="2" fill="#F59E0B"/>')
    parcalar.append('<text x="243" y="227" fill="#334155" font-size="8.8">p95 Bekleme (ms)</text>')

    parcalar.append('<line x1="382" y1="18" x2="382" y2="225" stroke="#E2E8F0" stroke-width="1.2"/>')

    # Sag: Bloke Olma Orani (%) + CPU (%)
    parcalar.append('<text x="572" y="24" text-anchor="middle" fill="#0F2C59" font-size="11.5" font-weight="700">B) İş Parçacığı Bloke Oranı (%) ve CPU Kullanımı</text>')
    rx0, ry0, rw, rh = 424, 42, 315, 150
    for tick in [0, 25, 50, 75, 100]:
        y = ry0 + rh - (tick / 100.0) * rh
        parcalar.append(f'<line x1="{rx0}" y1="{y:.1f}" x2="{rx0+rw}" y2="{y:.1f}" stroke="#E2E8F0" stroke-width="1"/>')
        parcalar.append(f'<text x="{rx0-6}" y="{y+3.5:.1f}" text-anchor="end" fill="#64748B" font-size="8.5">%{tick}</text>')
    parcalar.append(f'<line x1="{rx0}" y1="{ry0+rh}" x2="{rx0+rw}" y2="{ry0+rh}" stroke="#475569" stroke-width="1.2"/>')

    renk_blk = ["#10B981", "#059669", "#DC2626", "#D97706", "#7C3AED"]
    adim2 = rw / 5.0
    bw2 = 38
    for i, d in enumerate(veriler):
        val = d["bloke_orani_yuzde"]
        bh = max(3.0, (val / 100.0) * rh)
        bx = rx0 + i * adim2 + (adim2 - bw2) / 2.0
        by = ry0 + rh - bh
        parcalar.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw2}" height="{bh:.1f}" rx="4" fill="{renk_blk[i]}"/>')
        lbl_blk = tr_sayi(val, 2) if val < 1.0 else tr_sayi(val, 1)
        parcalar.append(f'<text x="{bx+bw2/2:.1f}" y="{by-5:.1f}" text-anchor="middle" fill="#0F172A" font-size="8.6" font-weight="700">%{lbl_blk}</text>')
        parcalar.append(f'<text x="{bx+bw2/2:.1f}" y="{ry0+rh+15}" text-anchor="middle" fill="#334155" font-size="8.8" font-weight="600">{kisa[i]}</text>')
        parcalar.append(f'<text x="{bx+bw2/2:.1f}" y="{ry0+rh+28}" text-anchor="middle" fill="#64748B" font-size="7.8">CPU %{tr_sayi(d["cpu_yuzde"],2)}</text>')

    parcalar.append('</svg>')
    return "\n".join(parcalar)


def svg_deney5_akis_ve_deney3_kurban():
    """Sekil 6: Solda Deney 3 kurban adalet dagilimi, sagda Deney 5 dongusel akis korunumu."""
    return """
<svg viewBox="0 0 760 220" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">
  <defs>
    <marker id="ok6" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1D5B79"/>
    </marker>
  </defs>
  <rect x="2" y="2" width="756" height="216" rx="9" fill="#FFFFFF" stroke="#CBD5E1"/>

  <!-- Sol: Deney 3 Dönen Kurban Adaleti -->
  <text x="188" y="24" text-anchor="middle" fill="#0F2C59" font-size="11.2" font-weight="700">A) Deney 3 Kurban Seçimi Adaleti (2.409 Kurtarma)</text>
  <line x1="56" y1="168" x2="342" y2="168" stroke="#475569" stroke-width="1.2"/>
  <line x1="56" y1="48" x2="342" y2="48" stroke="#E2E8F0" stroke-width="1"/>
  <line x1="56" y1="88" x2="342" y2="88" stroke="#E2E8F0" stroke-width="1"/>
  <line x1="56" y1="128" x2="342" y2="128" stroke="#E2E8F0" stroke-width="1"/>
  <text x="50" y="51" text-anchor="end" fill="#64748B" font-size="8.5">750</text>
  <text x="50" y="91" text-anchor="end" fill="#64748B" font-size="8.5">500</text>
  <text x="50" y="131" text-anchor="end" fill="#64748B" font-size="8.5">250</text>
  <text x="50" y="171" text-anchor="end" fill="#64748B" font-size="8.5">0</text>

  <!-- Ideal ortalama cizgisi (cubuklarin arkasinda, etiketlerle cakismaz) -->
  <line x1="56" y1="71.6" x2="342" y2="71.6" stroke="#64748B" stroke-width="1.1" stroke-dasharray="4 3"/>

  <!-- 614, 596, 625, 574 -->
  <rect x="76"  y="69.8" width="44" height="98.2" rx="4" fill="#DC2626"/>
  <text x="98"  y="62" text-anchor="middle" fill="#7F1D1D" font-size="9" font-weight="700">614</text>
  <text x="98"  y="183" text-anchor="middle" fill="#334155" font-size="9" font-weight="600">C1 (A→B)</text>

  <rect x="144" y="72.6" width="44" height="95.4" rx="4" fill="#EF4444"/>
  <text x="166" y="65" text-anchor="middle" fill="#7F1D1D" font-size="9" font-weight="700">596</text>
  <text x="166" y="183" text-anchor="middle" fill="#334155" font-size="9" font-weight="600">C2 (A→B)</text>

  <rect x="212" y="68.0" width="44" height="100.0" rx="4" fill="#1D5B79"/>
  <text x="234" y="60" text-anchor="middle" fill="#0F2C59" font-size="9" font-weight="700">625</text>
  <text x="234" y="183" text-anchor="middle" fill="#334155" font-size="9" font-weight="600">C3 (B→A)</text>

  <rect x="280" y="76.2" width="44" height="91.8" rx="4" fill="#2563EB"/>
  <text x="302" y="67" text-anchor="middle" fill="#1E3A8A" font-size="9" font-weight="700">574</text>
  <text x="302" y="183" text-anchor="middle" fill="#334155" font-size="9" font-weight="600">C4 (B→A)</text>

  <text x="198" y="203" text-anchor="middle" fill="#475569" font-size="8.6">İdeal ortalama: 602,3 (±%4,6 sapma — açlık gözlenmedi)</text>

  <line x1="376" y1="18" x2="376" y2="205" stroke="#E2E8F0" stroke-width="1.2"/>

  <!-- Sag: Deney 5 Akis Korunumu Diyagrami -->
  <text x="566" y="24" text-anchor="middle" fill="#0F2C59" font-size="11.2" font-weight="700">B) Deney 5 Döngüsel Akış Korunumu (60 sn)</text>

  <rect x="394" y="88" width="76" height="44" rx="6" fill="#DBEAFE" stroke="#2563EB" stroke-width="1.3"/>
  <text x="432" y="106" text-anchor="middle" fill="#1E3A8A" font-size="9.5" font-weight="700">P1, P2</text>
  <text x="432" y="120" text-anchor="middle" fill="#1E40AF" font-size="8.5">905 giriş</text>

  <rect x="508" y="84" width="84" height="52" rx="6" fill="#FEF3C7" stroke="#D97706" stroke-width="1.5"/>
  <text x="550" y="104" text-anchor="middle" fill="#92400E" font-size="10.5" font-weight="700">Tampon A[5]</text>
  <text x="550" y="120" text-anchor="middle" fill="#78350F" font-size="8.5">1.820 öğe (2,01×)</text>

  <rect x="656" y="88" width="84" height="44" rx="6" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.3"/>
  <text x="698" y="106" text-anchor="middle" fill="#14532D" font-size="9.5" font-weight="700">C9, C10</text>
  <text x="698" y="120" text-anchor="middle" fill="#166534" font-size="8.5">904 çıkış</text>

  <rect x="508" y="160" width="84" height="40" rx="6" fill="#EDE9FE" stroke="#7C3AED" stroke-width="1.5"/>
  <text x="550" y="177" text-anchor="middle" fill="#4C1D95" font-size="10" font-weight="700">Tampon B[5]</text>
  <text x="550" y="191" text-anchor="middle" fill="#5B21B6" font-size="8.5">915 döngü</text>

  <line x1="470" y1="110" x2="506" y2="110" stroke="#1D5B79" stroke-width="1.8" marker-end="url(#ok6)"/>
  <line x1="592" y1="110" x2="654" y2="110" stroke="#1D5B79" stroke-width="1.8" marker-end="url(#ok6)"/>
  <path d="M 530 136 L 530 158" stroke="#7C3AED" stroke-width="1.8" marker-end="url(#ok6)"/>
  <text x="486" y="152" text-anchor="middle" fill="#5B21B6" font-size="8.2" font-weight="600">C1,C2 (915)</text>
  <path d="M 570 160 L 570 138" stroke="#7C3AED" stroke-width="1.8" marker-end="url(#ok6)"/>
  <text x="634" y="152" text-anchor="middle" fill="#5B21B6" font-size="8.2" font-weight="600">C3..C8 (915)</text>

  <text x="566" y="64" text-anchor="middle" fill="#0F766E" font-size="8.8" font-weight="600">Teorik geometrik seri 1 + 1/2 + 1/4 + ... = 2,00× | Ölçülen: 2,011×</text>
</svg>
"""


def html_olustur(veriler, uyeler):
    d1, d2, d3, d4, d5 = veriler[0], veriler[1], veriler[2], veriler[3], veriler[4]
    olcek = d2["uretim_verim_sn"] / d1["uretim_verim_sn"]

    uye_satirlari = "\n".join(
        f"<tr><td>{i+1}</td><td>{html.escape(u)}</td></tr>"
        for i, u in enumerate(uyeler)
    )

    deney_tablo_satirlari = ""
    kisa_adlar = [
        "Deney 1: Düşük Yük",
        "Deney 2: Yüksek Yük",
        "Deney 3: Kilitlenme",
        "Deney 4: Darboğaz",
        "Deney 5: Döngüsel Bağ.",
    ]
    for ad, d in zip(kisa_adlar, veriler):
        deney_tablo_satirlari += f"""
        <tr>
          <td class="sol"><strong>{ad}</strong></td>
          <td>{tr_tam(d['toplam_uretim'])} / {tr_tam(d['toplam_tuketim'])}</td>
          <td>{tr_sayi(d['uretim_verim_sn'], 1)}</td>
          <td>{tr_sayi(d['ort_bekleme_ms'], 2)}</td>
          <td>{tr_sayi(d['p50_bekleme_ms'], 2)} / {tr_sayi(d['p95_bekleme_ms'], 1)}</td>
          <td>%{tr_sayi(d['bloke_orani_yuzde'], 2)}</td>
          <td>%{tr_sayi(d['cekisme_orani_yuzde'], 2)}</td>
          <td>%{tr_sayi(d['ort_tampon_doluluk_yuzde'], 1)}</td>
          <td>%{tr_sayi(d['cpu_yuzde'], 2)}</td>
          <td><strong>{tr_tam(d['kilitlenme_toplam'])}</strong> ({tr_sayi(d['kilitlenme_sikligi_sn'], 2)}/sn)</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>İşletim Sistemleri Dersi Projesi — Teknik Rapor</title>
<style>
  @page {{
    size: A4;
    margin: 16.5mm 16mm 16.5mm 16mm;
    @top-left {{
      content: "Sakarya Üniversitesi • Bilgisayar Mühendisliği Bölümü";
      font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
      font-size: 8.2pt;
      color: #64748B;
      border-bottom: 0.6pt solid #CBD5E1;
      padding-bottom: 3pt;
      margin-bottom: 6pt;
    }}
    @top-right {{
      content: "2026–2027 Güz • İşletim Sistemleri Projesi";
      font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
      font-size: 8.2pt;
      color: #64748B;
      border-bottom: 0.6pt solid #CBD5E1;
      padding-bottom: 3pt;
      margin-bottom: 6pt;
    }}
    @bottom-left {{
      content: "Çoklu İş Parçacıklı Üretici–Tüketici ve Çift Katmanlı Kilitlenme Analiz Sistemi";
      font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
      font-size: 8pt;
      color: #64748B;
    }}
    @bottom-right {{
      content: "Sayfa " counter(page) " / " counter(pages);
      font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
      font-size: 8.2pt;
      font-weight: 600;
      color: #0F2C59;
    }}
  }}
  @page :first {{
    margin: 0;
    @top-left {{ content: none; }}
    @top-right {{ content: none; }}
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "Segoe UI", Arial, sans-serif;
    font-size: 9.25pt;
    line-height: 1.46;
    color: #1E293B;
    margin: 0;
    padding: 0;
  }}

  /* Kapak Sayfasi */
  .kapak {{
    width: 210mm;
    height: 297mm;
    position: relative;
    background: linear-gradient(155deg, #0F2C59 0%, #163A70 52%, #1D5B79 100%);
    color: #FFFFFF;
    padding: 28mm 22mm 24mm 22mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
  }}
  .kapak-serit {{
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 11mm;
    background: #F59E0B;
  }}
  .kapak-ust {{
    border-left: 3px solid #F59E0B;
    padding-left: 14px;
  }}
  .kapak-uni {{
    font-size: 13pt;
    font-weight: 700;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: #FDE68A;
  }}
  .kapak-bolum {{
    font-size: 11pt;
    color: #E2E8F0;
    margin-top: 4px;
  }}
  .kapak-ders {{
    margin-top: 10px;
    display: inline-block;
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.25);
    padding: 5px 12px;
    border-radius: 20px;
    font-size: 9.5pt;
    color: #F8FAFC;
  }}
  .kapak-orta {{
    margin-top: 10mm;
  }}
  .kapak-etiket {{
    font-size: 10pt;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: #93C5FD;
    font-weight: 700;
  }}
  .kapak-baslik {{
    font-size: 25pt;
    line-height: 1.22;
    font-weight: 800;
    margin: 12px 0 16px 0;
    color: #FFFFFF;
  }}
  .kapak-altbaslik {{
    font-size: 11.5pt;
    line-height: 1.55;
    color: #DBEAFE;
    max-width: 155mm;
  }}
  .kapak-ozet-kartlar {{
    display: flex;
    gap: 12px;
    margin-top: 14mm;
  }}
  .kart {{
    flex: 1;
    background: rgba(255,255,255,0.09);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 8px;
    padding: 11px 12px;
  }}
  .kart-deger {{
    font-size: 15pt;
    font-weight: 800;
    color: #FDE68A;
  }}
  .kart-ad {{
    font-size: 8.5pt;
    color: #E2E8F0;
    margin-top: 2px;
  }}
  .kapak-alt {{
    background: rgba(15, 23, 42, 0.35);
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 10px;
    padding: 14px 18px;
  }}
  .kapak-alt h3 {{
    margin: 0 0 8px 0;
    font-size: 9.5pt;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #FDE68A;
    border: none;
    padding: 0;
  }}
  .kapak-tablo {{
    width: 100%;
    border-collapse: collapse;
    font-size: 9.5pt;
  }}
  .kapak-tablo th, .kapak-tablo td {{
    text-align: left;
    padding: 5px 8px;
    border-bottom: 1px solid rgba(255,255,255,0.12);
    color: #F8FAFC;
  }}
  .kapak-meta {{
    display: flex;
    justify-content: space-between;
    margin-top: 10px;
    font-size: 8.8pt;
    color: #CBD5E1;
  }}

  /* Icerik Basliklari */
  h1 {{
    font-size: 13.8pt;
    color: #0F2C59;
    border-bottom: 1.8px solid #0F2C59;
    padding-bottom: 3px;
    margin: 12px 0 7px 0;
    page-break-after: avoid;
  }}
  h1 .no {{
    display: inline-block;
    background: #0F2C59;
    color: #FFFFFF;
    font-size: 9.8pt;
    padding: 1px 7px;
    border-radius: 4px;
    margin-right: 7px;
    vertical-align: 1px;
  }}
  h2 {{
    font-size: 10.6pt;
    color: #1D5B79;
    margin: 9px 0 4px 0;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 6px 0;
    text-align: justify;
  }}
  ul, ol {{
    margin: 3px 0 6.5px 0;
    padding-left: 17px;
  }}
  li {{
    margin-bottom: 2.8px;
  }}

  /* Bilgi kutulari */
  .kutu {{
    background: #F8FAFC;
    border-left: 3.5px solid #1D5B79;
    border-top: 0.7pt solid #E2E8F0;
    border-right: 0.7pt solid #E2E8F0;
    border-bottom: 0.7pt solid #E2E8F0;
    border-radius: 0 6px 6px 0;
    padding: 8px 12px;
    margin: 9px 0 11px 0;
    page-break-inside: avoid;
  }}
  .kutu-uyari {{
    background: #FEF2F2;
    border-left-color: #DC2626;
    border-color: #FECACA;
    border-left-width: 3.5px;
  }}
  .kutu-baslik {{
    font-weight: 700;
    color: #0F2C59;
    margin-bottom: 3px;
    font-size: 9.5pt;
  }}
  .kutu-uyari .kutu-baslik {{
    color: #991B1B;
  }}

  /* Tablolar */
  table.veri {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 11px 0;
    font-size: 8.4pt;
    page-break-inside: avoid;
  }}
  table.veri thead th {{
    background: #0F2C59;
    color: #FFFFFF;
    font-weight: 600;
    padding: 6px 5px;
    text-align: center;
    border: 0.5pt solid #0F2C59;
  }}
  table.veri thead th.sol {{ text-align: left; }}
  table.veri tbody td {{
    padding: 5.2px 5px;
    text-align: center;
    border-bottom: 0.6pt solid #CBD5E1;
  }}
  table.veri tbody td.sol {{ text-align: left; }}
  table.veri tbody tr:nth-child(even) {{
    background: #F8FAFC;
  }}

  /* Sekiller */
  .sekil {{
    margin: 9px 0 12px 0;
    page-break-inside: avoid;
    text-align: center;
  }}
  .sekil-alt {{
    font-size: 8.4pt;
    color: #475569;
    margin-top: 4px;
    font-style: italic;
  }}

  /* Iki kolonlu ozet grid */
  .iki-kolon {{
    display: flex;
    gap: 12px;
    margin: 7px 0 10px 0;
    page-break-inside: avoid;
  }}
  .kolon {{
    flex: 1;
    background: #F8FAFC;
    border: 0.7pt solid #CBD5E1;
    border-radius: 6px;
    padding: 9px 11px;
  }}
  .kolon h3 {{
    margin: 0 0 5px 0;
    font-size: 9.8pt;
    color: #0F2C59;
  }}
  .sayfa-sonu {{
    page-break-before: always;
  }}
</style>
</head>
<body>

<!-- ==================== KAPAK SAYFASI ==================== -->
<div class="kapak">
  <div class="kapak-serit"></div>
  <div class="kapak-ust">
    <div class="kapak-uni">Sakarya Üniversitesi</div>
    <div class="kapak-bolum">Bilgisayar ve Bilişim Bilimleri Fakültesi — Bilgisayar Mühendisliği Bölümü</div>
    <div class="kapak-ders">2026 – 2027 Güz Dönemi • İşletim Sistemleri Dersi Projesi</div>
  </div>

  <div class="kapak-orta">
    <div class="kapak-etiket">Teknik Proje Raporu</div>
    <div class="kapak-baslik">Çoklu İş Parçacıklı Üretici–Tüketici, Çift Katmanlı Kilitlenme Analizi ve Performans Değerlendirme Sistemi</div>
    <div class="kapak-altbaslik">
      POSIX iş parçacıkları, izlenebilir karşılıklı dışlama kilitleri, Kaynak Tahsis Grafiği (RAG) /
      Bekleme Grafiği (WFG) tabanlı gerçek zamanlı kilitlenme tespiti, dönen kurban kurtarması ve
      beş farklı eşzamanlılık iş yükü altında deneysel başarım analizi.
    </div>

    <div class="kapak-ozet-kartlar">
      <div class="kart">
        <div class="kart-deger">5 × 60 sn</div>
        <div class="kart-ad">Resmi Performans Deneyi</div>
      </div>
      <div class="kart">
        <div class="kart-deger">{tr_sayi(d2['uretim_verim_sn'], 1)}/sn</div>
        <div class="kart-ad">Tepe Sistem Verimi (Deney 2)</div>
      </div>
      <div class="kart">
        <div class="kart-deger">{tr_tam(d3['kilitlenme_toplam'])}</div>
        <div class="kart-ad">Yakalanan WFG Kilitlenmesi</div>
      </div>
      <div class="kart">
        <div class="kart-deger">0</div>
        <div class="kart-ad">Yanlış Pozitif Kilitlenme</div>
      </div>
    </div>
  </div>

  <div class="kapak-alt">
    <h3>Proje Ekibi ve Teslim Bilgileri</h3>
    <table class="kapak-tablo">
      <thead>
        <tr><th style="width:45px;">#</th><th>Ad Soyad</th></tr>
      </thead>
      <tbody>
        {uye_satirlari}
      </tbody>
    </table>
    <div class="kapak-meta">
      <span><strong>Depo:</strong> github.com/semihalici/sau-os-pipeline-lab</span>
      <span><strong>Teslim Tarihi:</strong> Aralık 2026</span>
    </div>
  </div>
</div>

<!-- ==================== BOLUM 1: GIRIS ==================== -->
<h1><span class="no">1</span>Giriş</h1>

<p>
Modern işletim sistemleri ve yüksek eşzamanlılıklı sunucu yazılımları; görev kuyruklama, veri akış hatları
(data pipelines), zamanlama (scheduling) ve paylaşılan bellek kaynaklarının güvenli paylaşımı gibi temel
sorunları çoklu iş parçacıklı (multithreaded) mimarilerle çözer. Bu tür sistemlerde paylaşılan sınırlı
tamponlar üzerinde aynı anda okuma ve yazma yapan iş parçacıklarının doğru koordine edilmemesi; yarış
durumlarına (race condition), veri bozulmasına, kaynak açlığına (starvation) ve sistemin tamamen durmasına
yol açan kilitlenmelere (deadlock) neden olmaktadır.
</p>

<p>
Bu projede, C11 standardı ve POSIX iş parçacığı kütüphanesi kullanılarak yapılandırılabilir bir
<strong>Üretici–Tüketici ve Ara-İşleyici Veri Hattı Simülatörü</strong> geliştirilmiştir. Uygulama yalnızca temel
üretici–tüketici senkronizasyonunu gerçekleştirmekle kalmamakta; aynı zamanda çalışma anında iş parçacıklarının
kaynak bekleme ilişkilerini modelleyen <strong>Çift Katmanlı Kaynak Tahsis Grafiği (RAG) ve Bekleme Grafiği (WFG)</strong>
tabanlı özgün bir kilitlenme gözcüsü ile yansız bekleme dağılımı (ortalama, medyan p50 ve p95), bloklanma oranı,
kilit çekişmesi ve işlemci kullanımı ölçen kapsamlı bir telemetri motoru sunmaktadır.
</p>

<div class="iki-kolon">
  <div class="kolon">
    <h3>Projenin Temel Hedefleri</h3>
    <ul>
      <li>İstenen sayıda tampon ve iş parçacığını harici yapılandırma dosyasından hatasız ayrıştırmak.</li>
      <li>Sınırlı dairesel tamponlarda sıfır veri kaybı ve kesin karşılıklı dışlama sağlamak.</li>
      <li>Bir tampondan tüketip diğerine üreten ara-işleyici (ör. B→C3→A) zincirlerini desteklemek.</li>
      <li>Döngüsel bekleme, bloke iş parçacıkları ve kaynak çekişmesini gerçek zamanlı tespit etmek.</li>
    </ul>
  </div>
  <div class="kolon">
    <h3>Kapsam ve Doğrulama Yaklaşımı</h3>
    <ul>
      <li>Linux ve macOS ortamlarında ek bağımlılık olmadan taşınabilir POSIX C11 derlemesi.</li>
      <li>Ayrıştırıcı, tampon veri bütünlüğü ve RAG/WFG döngü algılaması için 11 otomatik birim testi.</li>
      <li>Şartnamedeki beş farklı iş yükü senaryosunun her birinin tam 60 saniye gerçek zamanlı ölçümü.</li>
      <li>Kilitlenme kurtarmalı ve kurtarmasız modların nicel performans karşılaştırması.</li>
    </ul>
  </div>
</div>

<p>
Raporun devamında sırasıyla sistemin modüler tasarım yaklaşımı (Bölüm 2), senkronizasyon ve izlenebilir kilit
mimarisi (Bölüm 3), çift katmanlı kilitlenme tespit ve kurtarma yöntemi (Bölüm 4), beş resmi deneyin
yapılandırma ve gözlemleri (Bölüm 5), karşılaştırmalı performans değerlendirmesi (Bölüm 6) ve elde edilen
mühendislik çıkarımları (Bölüm 7) sunulmaktadır.
</p>

<!-- ==================== BOLUM 2: TASARIM YAKLASIMI ==================== -->
<h1><span class="no">2</span>Tasarım Yaklaşımı</h1>

<p>
Sistem tasarlanırken sabit iki tampon varsayımından kaçınılarak <strong>genelleştirilmiş kanal-tabanlı
modüler bir mimari</strong> benimsenmiştir. Sorumluluklar sekiz bağımsız bileşene ayrılmış; modüller arası
bağımlılıklar yönlü çevrimsiz bir yapı (DAG) izleyecek biçimde kurgulanmıştır. Özellikle kilitlenme gözcüsü,
tampon modülünün iç detaylarını doğrudan bilmek yerine geri çağırım (callback) arayüzü üzerinden iletişim
kurarak hem yüksek test edilebilirlik hem de sıfır iç kilitlenme riski kazanmıştır.
</p>

<div class="sekil">
  {svg_mimari_diyagram()}
  <div class="sekil-alt">Şekil 1: Sistemin katmanlı modüler mimarisi, veri hattı akışı ve bağımsız RAG/WFG gözcü etkileşimi.</div>
</div>

<h2>2.1 İki Geçişli Yapılandırma Ayrıştırıcısı</h2>
<p>
Yapılandırma dosyaları tampon boyutlarını, saniye cinsinden toplam çalışma süresini, üretici–tüketici–ara-işleyici
bağlantılarını ve milisaniye cinsinden zamanlama parametrelerini içerir. Klasik tek geçişli ayrıştırıcılar,
satır sırasına veya iş parçacığı isimlendirme öneklerine (örneğin P veya C harfiyle başlamaya) bağımlı kalarak
kırılganlık gösterir. Geliştirilen ayrıştırıcı bu kısıtı aşmak için üç aşamalı bir doğrulama uygular: önce
satır içi ve tam satır açıklamalar temizlenerek tüm tampon tanımları ile süre yönergeleri toplanır; ardından
bağlantı ifadeleri tanımlı tampon kümesine göre üretici, saf tüketici veya ara-işleyici olarak sınıflandırılır;
son aşamada ise zamanlama değerleri eşleştirilir. En az üç iş parçacığı kuralı, pozitif tampon boyutları ve
tanımsız tampon başvuruları satır numaralı Türkçe hata mesajlarıyla denetlenir.
</p>

<h2>2.2 Zamanlama Hassasiyeti ve Taşınabilirlik Kararları</h2>
<p>
Ödev yönergesinde iş parçacığı zamanlaması kavramsal olarak uyuma işleviyle ifade edilmekle birlikte, tüm
yapılandırma örnekleri ve deney senaryoları <strong>2 ms ile 100 ms aralığında milisaniye hassasiyetli</strong>
aralıklar tanımlamaktadır. Standart saniye tabanlı uyuma çağrısı bu çözünürlüğü sağlayamadığından, sistemde
POSIX uyumlu nanosaniye çözünürlüklü kesilebilir uyuma mekanizması tercih edilmiştir. Uzun bekleme süreleri
20 ms'lik alt dilimlere bölünerek her dilim başında sonlandırma bayrağı kontrol edilir; böylece çalışma süresi
dolduğunda veya kullanıcı kesme sinyali gönderdiğinde tüm iş parçacıkları gecikmesiz sonlanır.
</p>

<p>
Benzer biçimde, tüm geçen süre ve bekleme ölçümleri sistem saati ayarlamalarından etkilenmeyen
<strong>monotonik saat</strong> üzerinden nanosaniye düzeyinde alınmaktadır. Koşul değişkeni zaman aşımları ise
hem Linux hem de macOS çekirdeklerinde birebir taşınabilirlik sağlamak amacıyla standart gerçek zaman saatiyle
hesaplanmaktadır.
</p>

<h2>2.3 Düşük Çekişmeli Olay Günlüğü ve Rezervuar Telemetrisi</h2>
<p>
Yüksek yüklü eşzamanlı senaryolarda (örneğin 20 iş parçacığının saniyede 800'ün üzerinde işlem gerçekleştirdiği
Deney 2'de) her olayı senkron olarak terminale yazdırmak, giriş/çıkış darboğazı oluşturarak ölçülen bekleme
sürelerini yapay biçimde bozar. Bu etkiyi ortadan kaldırmak için iki temel önlem alınmıştır:
</p>
<ul>
  <li><strong>Biçimlendirme ve Yazım Ayrımı:</strong> Olay günlüğü modülü metin biçimlendirmesini kilit dışında
  yerel bellekte hazırlar, yalnızca dosya/terminal yazım anında kısa süreli karşılıklı dışlama uygular ve dosya
  akışında 64 KB'lık kullanıcı alanı tamponu kullanır. Üretim, tüketim, kilit alma/bırakma ve kilitlenme olayları
  nedensel sırayı koruyarak zaman damgalı biçimde kaydedilir.</li>
  <li><strong>Kilitsiz Yerel Telemetri ve Algorithm R Örneklemesi:</strong> Her iş parçacığı kendi üretim, tüketim
  ve bekleme sayaçlarını paylaşımsız yerel bellekte tutar. Ortalama beklemenin yanı sıra aykırı değerleri (tail
  latency) görebilmek için <em>Vitter'ın Algorithm R rezervuar örneklemesi</em> ile her iş parçacığında 2.048
  yansız bekleme örneği toplanarak medyan (p50) ve 95. yüzdelik (p95) değerleri hesaplanır.</li>
</ul>

<!-- ==================== BOLUM 3: SENKRONIZASYON TASARIMI ==================== -->
<h1><span class="no">3</span>Senkronizasyon Tasarımı</h1>

<p>
Paylaşılan sınırlı tamponlar, bellek tahsisi çalışma başında yapılan dairesel kuyruk (circular ring buffer)
yapısında modellenmiştir. Ekleme ve çıkarma işlemleri sabit zamanlıdır ve üretilen her tamsayı öğe, kaynak
üreticinin kimliğini ve sıra numarasını kodlayarak uçtan uca izlenebilirlik sağlar. Senkronizasyon katmanında
isimsiz POSIX semaforlarının bazı işletim sistemlerindeki taşınabilirlik kısıtlarından kaçınmak ve zaman aşımı/kurtarma
denetimini esnek tutmak amacıyla <strong>POSIX karşılıklı dışlama kilitleri (mutex) ve üçlü koşul değişkeni
(condition variable) mimarisi</strong> tasarlanmıştır.
</p>

<h2>3.1 İzlenebilir ve Kesilebilir Mantıksal Tampon Kilidi</h2>
<p>
Standart bir işletim sistemi mutex'i tek başına kullanıldığında, kilit üzerinde bloke olan bir iş parçacığının
ne kadar süredir beklediği, hangi kilit için kuyruğa girdiği veya bir kilitlenme döngüsünde kurban seçilerek
güvenle geri çekilip çekilemeyeceği dışarıdan yönetilemez. Bu projede her paylaşılan tampon, çok kısa süre
tutulan bir iç durum kilidi ve üç koşul değişkeni (<em>kilit serbest</em>, <em>tampon boş değil</em> ve
<em>tampon dolu değil</em>) üzerine kurulu <strong>izlenebilir mantıksal kilit</strong> sarmalayıcısı ile
korunmaktadır.
</p>

<div class="sekil">
  {svg_senkronizasyon_diyagram()}
  <div class="sekil-alt">Şekil 2: İş parçacığının izlenebilir tampon kilidi, dolu/boş koşul değişkenleri ve kurban kurtarma durum geçişleri.</div>
</div>

<h2>3.2 Karşılıklı Dışlama, Sahte Uyanma ve Kilit Hiyerarşisi</h2>
<ul>
  <li><strong>Kritik Bölge Koruması:</strong> Tamponun baş/son işaretçileri, öğe sayacı ve veri dizisine erişim
  yalnızca mantıksal kilidin sahibi olan tek bir iş parçacığı tarafından yapılır. Tampon doluysa üretici, boşsa
  tüketici mantıksal kilidi atomik biçimde serbest bırakıp ilgili koşul değişkeninde uykuya geçer; böylece
  karşı roldeki iş parçacıklarının kritik bölgeye girmesi güvence altına alınır.</li>
  <li><strong>Sahte Uyanmalara (Spurious Wakeup) Karşı Koruma:</strong> Tüm koşul beklemeleri tekil koşul
  denetimi yerine döngü içinde gerçekleştirilir. Uyanan bir iş parçacığı yalnızca bekleme koşulu gerçekten
  sağlandığında ve mantıksal kilidi yeniden devraldığında işleme devam eder.</li>
  <li><strong>Kesin Kilit Hiyerarşisi (İç Kilitlenmesizlik Garantisi):</strong> Sistemde üç farklı iç senkronizasyon
  alanı bulunur: tampon iç kilidi, RAG grafiği kilidi ve olay günlüğü kilidi. Tampon katmanı grafiği güncellerken
  yalnızca tek yönlü (<em>Tampon İç Kilidi → Grafik Kilidi</em>) geçiş yapar. Gözcü iş parçacığı ise grafik kilidini
  tutarken hiçbir tampon kilidine veya log kilidine dokunmaz; kurban uyandırma ve loglama çağrılarını grafik
  kilidini bıraktıktan sonra yürütür. Bu tek yönlü hiyerarşi, altyapının kendi içinde kilitlenmesini matematiksel
  olarak imkânsız kılar.</li>
  <li><strong>Ara-İşleyici Ayrık ve Zıt Kilit Protokolleri:</strong> Normal çalışma modunda bir ara-işleyici
  (örneğin B→C3→A), önce kaynak tamponun kilidini alıp öğeyi çeker ve kilidi hemen bırakır; hesaplama uykusunu
  kilit dışında tamamlayıp ardından hedef tamponun kilidini alır. Böylece hiçbir iş parçacığı aynı anda iki tampon
  kilidi tutmaz (Tut-ve-Bekle koşulu kırılır). Deney 3'te ise kilitlenmeyi yapay olarak oluşturmak amacıyla ara-işleyiciler
  ilk tampon kilidini bırakmadan karşı tampon kilidini isteyen zıt sıralı (A→B karşısında B→A) protokole geçirilir.</li>
</ul>

<div class="kutu">
  <div class="kutu-baslik">Senkronizasyon Doğruluk Kanıtı (Otomatik Stres Testi)</div>
  Eşzamanlı veri bütünlüğünü doğrulamak için 2 üretici ve 2 tüketici iş parçacığının 4 elemanlı dar bir tampon
  üzerinde 1.000 benzersiz tamsayı aktardığı otomatik stres testi uygulanmıştır. Test sonucunda üretilen öğelerin
  matematiksel toplamı ile tüketilen öğelerin toplamı birebir eşit çıkmış, ekleme ve çıkarma sayaçları tam 1.000
  değerine ulaşmış ve kapanışta tamponun tamamen boş kaldığı doğrulanmıştır (sıfır veri kaybı, sıfır yarış durumu).
</div>

<!-- ==================== BOLUM 4: KILITLENME TESPIT YONTEMI ==================== -->
<h1><span class="no">4</span>Kilitlenme (Deadlock) Tespit Yöntemi</h1>

<p>
Coffman koşulları uyarınca bir kilitlenmenin oluşabilmesi için <em>karşılıklı dışlama</em>, <em>tut-ve-bekle</em>,
<em>kesintisizlik</em> ve <em>döngüsel bekleme</em> şartlarının eşzamanlı sağlanması gerekir. Yalnızca sabit bir
zaman aşımıyla hareketsizlik arayan basit yaklaşımlar, gerçek bir kilitlenme ile yavaş üreticiden kaynaklanan
uzun süreli bir darboğazı birbirinden ayırt edemez ve yüksek oranda yanlış pozitif (false positive) üretir.
Bu sorunu aşmak amacıyla sistemde <strong>Çift Katmanlı RAG/WFG Gözcü Modülü</strong> tasarlanmıştır.
</p>

<div class="sekil">
  {svg_rag_wfg_diyagram()}
  <div class="sekil-alt">Şekil 3: Kaynak Tahsis Grafiğinden (RAG) Bekleme Grafiğine (WFG) indirgeme, 3-renkli DFS döngü tespiti ve Katman 2 kanal döngüsü modeli.</div>
</div>

<h2>4.1 Katman 1: Kilit Düzeyi Bekleme Grafiği (WFG) ve 3-Renkli DFS</h2>
<p>
Her iş parçacığı bir tampon kilidi beklemeye başladığında RAG üzerinde bir <em>istek kenarı</em> (T → R),
kilidi devraldığında ise bir <em>tahsis kenarı</em> (R → T) işler; kilidi bıraktığında kenarı kaldırır.
Bağımsız gözcü iş parçacığı her <strong>20 ms</strong>'de bir grafiğin tutarlı anlık görüntüsünü alarak bunu
iş parçacığından iş parçacığına yönlü <strong>Bekleme Grafiğine (WFG)</strong> indirger: eğer bir <em>u</em> iş
parçacığı <em>r</em> kilidini bekliyorsa ve <em>r</em> kilidi hâlihazırda <em>v</em> iş parçacığının
sahipliğindeyse WFG'ye <em>u → v</em> kenarı eklenir.
</p>

<p>
Oluşturulan WFG üzerinde yinelemeli (özyinelemesiz yığın tabanlı) <strong>3-Renkli Derinlik Öncelikli Arama
(Beyaz–Gri–Siyah DFS)</strong> çalıştırılır. Henüz ziyaret edilmemiş düğümler Beyaz, aktif arama yolundaki
düğümler Gri, tüm komşuları tükenmiş düğümler Siyah işaretlenir. Aramada Gri bir düğüme ulaşan her geri kenar
(back-edge), kesin bir <strong>döngüsel bekleme (circular wait)</strong> kanıtıdır. Ebeveyn dizisi geriye doğru
izlenerek döngünün tam zinciri — örneğin <em>C1 (11,5 ms) → [Kilit:B] → C3 (11,5 ms) → [Kilit:A] → C1</em> —
katılımcıların milisaniye cinsinden bloke süreleriyle birlikte kullanıcıya raporlanır.
</p>

<h2>4.2 Katman 2: Tampon Düzeyi Döngüsel Bağımlılık ve Darboğaz Ayrımı</h2>
<p>
Çok tamponlu veri hatlarında kilitler ayrı ayrı alınsa dahi, örneğin hem A hem B tamponunun aynı anda tamamen
dolması ve her iki tamponun tüm tüketicilerinin karşı tampona yazmak için bloke olması durumunda <strong>tampon
düzeyi kilitlenme</strong> oluşabilir. Gözcünün ikinci katmanı, her taramada tam dolu tamponları inceleyerek o
tamponu boşaltabilecek tek bir aktif (bloke olmamış) tüketici kalıp kalmadığını kontrol eder; tüm tüketiciler
başka bir dolu tamponda bekliyorsa kanal bağımlılık grafiğine yönlü kenar ekler ve yine 3-renkli DFS ile kanal
döngüsü arar. Buna karşılık üreticisi çalışan ancak yavaş olduğu için tamponun boş kaldığı darboğaz durumlarında
(Deney 4 ve Deney 5) hiçbir döngü kenarı oluşmaz; sistem bunu kilitlenme olarak değil, 500 ms eşiğini aşan
iş parçacıkları için <strong>uzun bloke / darboğaz uyarısı</strong> ve <strong>kaynak çekişme sayacı</strong> olarak
ayrı kategoride bildirir.
</p>

<h2>4.3 Çift Sayım Önleme ve Dönen Kurban Kurtarması</h2>
<p>
Kurtarma kapalıyken aynı donmuş döngünün her 20 ms'de bir yeni kilitlenme gibi sayılmasını önlemek için,
tespit edilen her döngü en küçük düğüm kimliğinden başlayacak biçimde kanonikleştirilip <strong>FNV-1a özet
imzasına</strong> dönüştürülür; imza değişmediği sürece olay tekil kilitlenme bölümü olarak sayılır.
60 saniyelik kilitlenme sıklığı ölçümünde sistemin ilk saniyede kilitlenip hareketsiz kalmaması için varsayılan
olarak <strong>dönen kurban seçimi (rotating victim rollback)</strong> etkindir: gözcü her yeni döngüde sıradaki
katılımcıyı kurban seçerek beklediği kilit koşulunu uyandırır, kurban elindeki ilk kilidi güvenle bırakıp
2–7 ms arası rastgele geri çekilme (jitter backoff) sonrası işlemi yineler. Dönen seçim politikası sayesinde
hiçbir iş parçacığı sürekli kurban edilmez ve açlık engellenir.
</p>

<!-- ==================== BOLUM 5: DENEYLER ==================== -->
<h1><span class="no">5</span>Deneyler</h1>

<p>
Sistemin farklı eşzamanlılık profilleri altındaki davranışını değerlendirmek amacıyla ödev şartnamesinde
tanımlanan <strong>beş resmi deney</strong> her biri tam <strong>60 saniye</strong> (t:60) sürecek
biçimde sırayla ve birbirini etkilemeyecek şekilde koşturulmuştur. Ek olarak, kilitlenme kurtarma mekanizmasının
etkisini somutlaştırmak amacıyla Deney 3 topolojisi kurtarma kapalı halde 10 saniyelik bir kontrol koşusuyla
(<em>Deney 3b</em>) ayrıca gözlemlenmiştir. Tüm deneylerde aynı derlenmiş çalıştırılabilir dosya, 20 ms gözcü
tarama periyodu ve yüksek çözünürlüklü telemetri alt sistemi kullanılmıştır.
</p>

<table class="veri">
  <thead>
    <tr>
      <th class="sol" style="width:17%;">Deney</th>
      <th style="width:16%;">Üreticiler</th>
      <th style="width:22%;">Tüketiciler / Topoloji</th>
      <th style="width:11%;">Tampon</th>
      <th class="sol" style="width:34%;">Test Edilen Davranış</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="sol"><strong>Deney 1: Düşük Yük</strong></td>
      <td>2 × 10 ms</td>
      <td>2 × 10 ms (A→C)</td>
      <td>A[6]</td>
      <td class="sol">Dengeli temel senaryo; düşük çekişme ve ideal tampon doluluğu.</td>
    </tr>
    <tr>
      <td class="sol"><strong>Deney 2: Yüksek Yük</strong></td>
      <td>10 × 10 ms</td>
      <td>10 × 10 ms (A→C)</td>
      <td>A[20]</td>
      <td class="sol">5 kat yüksek iş parçacığı sayısında verim ölçeklenmesi ve kilit rekabeti.</td>
    </tr>
    <tr>
      <td class="sol"><strong>Deney 3: Kilitlenme</strong></td>
      <td>4 × 10 ms (2→A, 2→B)</td>
      <td>5 × 10 ms (2 A→C→B, 2 B→C→A, 1 A→C)</td>
      <td>A[5], B[5]</td>
      <td class="sol">Zıt kilit sırası (A→B vs B→A) ile yapay AB-BA kilitlenme ve WFG tespiti.</td>
    </tr>
    <tr>
      <td class="sol"><strong>Deney 4: Darboğaz</strong></td>
      <td>4 × 50 ms</td>
      <td>10 × 10 ms (A→C)</td>
      <td>A[5]</td>
      <td class="sol">Yavaş üretici / hızlı tüketici dengesizliği; boş tampon bloklanması ve sıfır yanlış pozitif.</td>
    </tr>
    <tr>
      <td class="sol"><strong>Deney 5: Döngüsel Bağ.</strong></td>
      <td>2 × 100 ms (P→A)</td>
      <td>10 × 10 ms (2 A→B, 6 B→A, 2 A→C)</td>
      <td>A[5], B[5]</td>
      <td class="sol">A↔B geri besleme döngüsünde akış korunumu, çarpım etkisi ve B tüketicisi beklemesi.</td>
    </tr>
  </tbody>
</table>

<h2>5.1 Deneysel Ölçüm Bulguları Özeti</h2>
<p>
Beş resmi 60 saniyelik koşudan elde edilen ham CSV ölçümleri aşağıda toplu olarak sunulmaktadır. Her deneyde
gerçek çalışma süresi 60,03–60,08 sn aralığında kalmış, kapanışta hiçbir iş parçacığı asılı kalmamıştır.
</p>

<table class="veri">
  <thead>
    <tr>
      <th class="sol">Deney (60 sn)</th>
      <th>Üretim / Tüketim</th>
      <th>Verim (öğe/sn)</th>
      <th>Ort. Bekl. (ms)</th>
      <th>p50 / p95 (ms)</th>
      <th>Bloke Oranı</th>
      <th>Kilit Çekişme</th>
      <th>Tampon Doluluk</th>
      <th>CPU %</th>
      <th>Kilitlenme (Sıklık)</th>
    </tr>
  </thead>
  <tbody>
    {deney_tablo_satirlari}
  </tbody>
</table>

<h2>5.2 Deney Bazlı Gözlemler</h2>
<ul>
  <li><strong>Deney 1 (Düşük Yük):</strong> P1 ve P2 her biri tam 4.962 öğe üretmiş, C1 (4.962) ve C2 (4.959)
  bunları neredeyse sıfır bloklanma (%0,10) ile tüketmiştir. Kilit beklemesi ortalama 0,028 ms düzeyinde kalmış,
  A[6] tamponu %46,3 ortalama dolulukla ne taşma ne kuruma yaşamıştır.</li>
  <li><strong>Deney 2 (Yüksek Yük):</strong> 20 iş parçacığı 60 saniyede <strong>50.354 üretim / 50.340 tüketim</strong>
  gerçekleştirmiştir. Tüm üreticiler 5.025–5.044 aralığında son derece dengeli pay almıştır. Kilit çekişmesi
  Deney 1'e kıyasla 3,5 kat artarak %3,47'ye çıksa da A[20] kapasitesi sayesinde ortalama bekleme 0,132 ms'de
  tutulmuştur.</li>
  <li><strong>Deney 3 (Kilitlenme — Kurtarma Açık) ve Deney 3b (Kurtarma Kapalı):</strong> Zıt kilit sırası
  altında ilk kilitlenme simülasyonun <strong>0,024. saniyesinde</strong> (<em>C1 → Kilit:B → C3 → Kilit:A → C1</em>)
  yakalanmıştır. 60 saniye boyunca toplam <strong>2.409 kilitlenme (40,10/sn)</strong> tespit edilmiş ve tamamı
  kurban geri çekilmesiyle çözülmüştür. Kilit çekişmesi %92,99'a fırlamış, iş parçacıkları zamanlarının %85,44'ünü
  bloke geçirmiş ve verim 13,77 öğe/sn'ye düşmüştür. Buna karşın kurtarmanın kapatıldığı 10 saniyelik Deney 3b
  kontrolünde, 0,030. saniyedeki ilk kilitlenmenin ardından tüm 9 iş parçacığı kilit kuyruğunda donmuş, bloke
  oranı <strong>%99,85</strong>'e çıkmış, tüketim <strong>0 öğede</strong> kalmış ve gözcü aynı döngüyü yalnızca
  1 kez sayarak (çift sayım olmadan) 10. saniyede sistemin güvenle kapanmasını sağlamıştır.</li>
  <li><strong>Deney 4 (Darboğaz):</strong> 4 yavaş üretici (50 ms) 60 saniyede 3.607 öğe üretmiş, 10 hızlı
  tüketici (10 ms) tamamını anında tüketerek A[5] tamponunu %0,67 ortalama dolulukta (neredeyse sürekli boş)
  bırakmıştır. Üreticiler 0,000 sn bloke kalırken her bir tüketici ~55,1 sn boyunca boş tampon beklemiştir.
  Gözcü 61 darboğaz uyarısı üretmesine karşın <strong>0 yanlış pozitif kilitlenme</strong> raporlamıştır.</li>
  <li><strong>Deney 5 (Döngüsel Bağımlılık):</strong> P1 ve P2 toplam 905 harici öğe üretmiş, C9 ve C10 tam
  904 öğeyi sistemden çıkarmıştır (kütle korunumu %99,9). C1 ve C2'nin A'dan B'ye aktardığı 915 öğenin tamamı
  C3–C8 tarafından B'den A'ya geri döndürülmüş; böylece A tamponu toplam 1.820 öğe işlemiştir. 6 adet B→A
  ara-işleyicisi seyrek gelen B öğeleri yüzünden ~57,9 sn bloke kalmış (ort. 330–419 ms bekleme), buna karşın
  ayrık kilit protokolü sayesinde hiç kilitlenme oluşmamıştır.</li>
</ul>

<!-- ==================== BOLUM 6: PERFORMANS DEGERLENDIRMESI ==================== -->
<h1><span class="no">6</span>Performans Değerlendirmesi</h1>

<p>
Beş deneyden elde edilen telemetri verileri; eşzamanlı ölçeklenebilirlik, kilit çekişmesi ile bekleme süresi
ilişkisi, kilitlenmenin verim üzerindeki yıkıcı maliyeti ve topoloji kaynaklı darboğaz dinamikleri açısından
dört eksende analiz edilmiştir.
</p>

<div class="sekil">
  {svg_verim_ve_cekisme(veriler)}
  <div class="sekil-alt">Şekil 4: Beş deneyin (A) saniye başına üretim verimi ve (B) kilit çekişme oranı ile ortalama tampon doluluğu karşılaştırması.</div>
</div>

<h2>6.1 Ölçeklenebilirlik ve Kilit Çekişmesi Analizi (Deney 1 vs. Deney 2)</h2>
<p>
Deney 1'den Deney 2'ye geçildiğinde iş parçacığı sayısı tam 5 kat (4'ten 20'ye), tampon kapasitesi ise 3,33 kat
(6'dan 20'ye) artırılmıştır. Ölçülen verim 165,18 öğe/sn'den 838,68 öğe/sn'ye yükselerek <strong>{tr_sayi(olcek, 2)} kat
ölçeklenme</strong> göstermiştir. Bu neredeyse ideal doğrusal ölçeklenmenin temel nedeni, kritik bölge içinde
yalnızca birkaç nanosaniyelik dairesel kuyruk işaretçi güncellemesi yapılması ve 10 ms'lik hesaplama/uyuma
sürelerinin tamamen kilit dışında icra edilmesidir. Amdahl Yasası perspektifinden seri kesir çok küçük kaldığı
için 20 iş parçacığı altında bile kilit çekişmesi yalnızca %3,47 düzeyinde kalmış, işlemci kullanımı ise %0,72'den
%2,60'a son derece ekonomik biçimde artmıştır. Üstelik A[20] tamponu üretici–tüketici varış dalgalanmalarını
daha iyi emdiği için Deney 2'de ortalama bekleme süresi (0,132 ms) Deney 1'in (0,437 ms) bile altına inmiştir.
</p>

<div class="sekil">
  {svg_bekleme_ve_bloke(veriler)}
  <div class="sekil-alt">Şekil 5: Beş deneyin (A) ortalama ve p95 bekleme süreleri (ms) ile (B) toplam iş parçacığı bloke oranı (%) ve CPU kullanımı.</div>
</div>

<h2>6.2 Kilitlenme Maliyeti ve Kurtarma Adaleti (Deney 3 vs. Deney 3b)</h2>
<p>
Deney 3, eşzamanlı yazılımlarda kilit sıralama ihlalinin (AB-BA) yıkıcı etkisini nicel olarak ortaya koymaktadır.
Toplam 4 üretici teorik olarak 330+ öğe/sn üretebilecek kapasitedeyken, zıt kilit sırası nedeniyle oluşan
saniyede 40,10 kilitlenme ve %92,99 kilit çekişmesi verimi <strong>13,77 öğe/sn</strong>'ye (%96'nın üzerinde
verim kaybına) indirmiştir. Üstelik kilitlerin uzun süre tutulması A ve B tamponlarını %98,62 doluluğa kilitleyerek
üreticilerin de (özellikle B üreticileri P3 ve P4'ün) ~59,8 sn boyunca bloke kalmasına yol açmıştır.
</p>

<p>
Bununla birlikte, gözcünün dönen kurban kurtarma stratejisi sistemi kurtarmasız senaryodaki %100 durma
halinden (Deney 3b: 0 tüketim, %99,85 bloke) kurtararak kontrollü ilerleme sağlamıştır. Şekil 6A'da görüldüğü
gibi 2.409 geri çekilme, döngüye katılan dört ara-işleyici arasında <strong>C1: 614, C2: 596, C3: 625, C4: 574</strong>
biçiminde ideal ortalama olan 602,3 etrafında ±%4,6 dar bir bantta dağılarak tam adalet sağlamıştır.
</p>

<div class="sekil">
  {svg_deney5_akis_ve_deney3_kurban()}
  <div class="sekil-alt">Şekil 6: (A) Deney 3'te dönen kurban seçiminin 4 ara-işleyici arasındaki adil dağılımı ve (B) Deney 5 döngüsel akış korunumu.</div>
</div>

<h2>6.3 Kilit Beklemesi ile Tampon Darboğazının Ayrıştırılması (Deney 4 ve Deney 5)</h2>
<p>
Deney 4 ve Deney 5'te toplam bekleme süreleri (sırasıyla 131,17 ms ve 197,27 ms) ve bloke oranları (%65,64
ve %78,16) son derece yüksektir; hatta ortalama bekleme süresi açısından Deney 3'ü (43,15 ms) aşmaktadır.
Ancak telemetri alt sistemimizin <em>kilit beklemesi</em> ile <em>tampon beklemesini</em> ayrı ölçmesi kritik
bir gerçeği açığa çıkarmaktadır:
</p>
<ul>
  <li>Deney 3'te ortalama kilit beklemesi <strong>33,20 ms</strong> iken, Deney 4 ve Deney 5'te kilit beklemesi
  yalnızca <strong>0,027–0,028 ms</strong> düzeyindedir (yaklaşık 1.200 kat daha düşük).</li>
  <li>Deney 4 ve 5'teki yüksek gecikmenin %99,9'u senkronizasyon çekişmesinden değil, <strong>tamponun boş
  kalmasından</strong> (doluluk %0,67 ve %0,36) kaynaklanmaktadır.</li>
  <li>Deney 5'te harici üreticiler dakikada 905 öğe üretmesine rağmen, A→B→A geri besleme halkasında her öğenin
  %50 olasılıkla C1/C2 üzerinden B'ye yönlenip C3–C8 üzerinden A'ya dönmesi nedeniyle A tamponu üzerindeki iç
  trafik teorik geometrik seri toplamı olan <em>2,00×</em> değerine neredeyse birebir uyarak <strong>2,011×
  (1.820 öğe)</strong> olarak gerçekleşmiştir. B tamponuna 6 tüketicinin atanması ise kaynak dengesizliği yaratarak
  p95 bekleme süresini 725,5 ms'ye ve en uzun tekil bloklanmayı 2.600 ms'ye çıkarmıştır.</li>
</ul>

<div class="kutu kutu-uyari">
  <div class="kutu-baslik">Önemli Performans Bulgusu: Neden Salt Zaman Aşımı Kilitlenme Tespiti Yetersizdir?</div>
  Deney 5'te C4 iş parçacığının tekil bekleme süresi 2.398 ms'ye kadar ulaşmıştır. Basit bir "1 saniye işlem
  yapmayan iş parçacığı kilitlenmiştir" kuralı kullanılsaydı, Deney 4 ve Deney 5 onlarca yanlış kilitlenme
  alarmı üretecekti. Geliştirilen WFG tabanlı 3-renkli DFS gözcüsü ise her iki deneyde de döngü olmadığını
  kesin biçimde doğrulayarak <strong>0 yanlış pozitif</strong> ile %100 sınıflandırma doğruluğu göstermiştir.
</div>

<!-- ==================== BOLUM 7: SONUC ==================== -->
<h1><span class="no">7</span>Sonuç</h1>

<p>
Bu projede, işletim sistemlerinin temel eşzamanlılık problemlerinden biri olan çoklu iş parçacıklı
Üretici–Tüketici ve zincirleme veri hattı problemi, C11 ve POSIX iş parçacıkları üzerinde sıfırdan,
taşınabilir ve modüler bir mimariyle gerçekleştirilmiştir. Tasarlanan sistem tüm şartname gereksinimlerini
karşılamış; 11 otomatik birim testi ve beş ayrı 60 saniyelik deneysel senaryo ile uçtan uca doğrulanmıştır.
</p>

<h2>7.1 Elde Edilen Temel Kazanımlar</h2>
<ol>
  <li><strong>Ölçeklenebilir ve Güvenli Senkronizasyon:</strong> Kısa kritik bölgeler ve ayrık kilit protokolü
  sayesinde 20 iş parçacıklı yüksek yük altında 50.354 öğe sıfır veri kaybı, %3,47 gibi düşük kilit çekişmesi
  ve 5,08 kat doğrusal verim artışıyla işlenmiştir.</li>
  <li><strong>Kesin Kilitlenme Analizi ve Sıfır Yanlış Pozitif:</strong> Çift Katmanlı RAG/WFG gözcüsü,
  Deney 3'te zıt kilit sırasından doğan 2.409 gerçek AB-BA kilitlenmesini tam döngü yoluyla tespit edip
  dönen kurban mekanizmasıyla adil biçimde kurtarmış; buna karşılık yoğun darboğaz yaşanan Deney 4 ve Deney 5'te
  hiçbir yanlış kilitlenme uyarısı vermeden uzun bloklanmaları doğru biçimde ayrıştırmıştır.</li>
  <li><strong>Derinlemesine Performans Görünürlüğü:</strong> Kilit beklemesi, tampon beklemesi, medyan/p95
  gecikmeler, tampon doluluk oranları ve süreç CPU kullanımının birlikte ölçülmesi; darboğazların nedenini
  tahmine bırakmadan nicel olarak kanıtlamayı sağlamıştır.</li>
</ol>

<h2>7.2 Sınırlılıklar ve Gelecek Geliştirmeler</h2>
<p>
Mevcut tasarımda izlenebilir tampon kilidi tek süreç içi POSIX iş parçacıkları arasında çalışmaktadır ve
gözcü 20 ms'lik periyodik tarama yapmaktadır. İleriye dönük çalışmalarda bu mimari üç yönde genişletilebilir:
(i) çok süreçli (multi-process) uygulamalar için paylaşılan bellek (shared memory) destekli RAG yapısı,
(ii) Deney 3'teki zıt kilit sıralamasını çalışma anında önlemek üzere küresel kilit sıralama (lock ordering)
veya Bankacı Algoritması tabanlı önleyici tahsis modu ve (iii) Deney 4–5 gibi dengesiz iş yüklerinde boşta
bekleyen tüketici havuzunu dinamik olarak ölçekleyen uyarlanabilir iş parçacığı havuzu (adaptive thread pool).
</p>

<div class="kutu">
  <div class="kutu-baslik">Özet Değerlendirme</div>
  Gerçekleştirilen deneyler, eşzamanlı sistemlerde başarımın yalnızca iş parçacığı sayısını artırmakla değil;
  doğru tampon boyutlandırması, katı kilit sıralama disiplini, kısa kritik bölgeler ve grafik tabanlı izleme
  araçlarıyla birlikte sağlandığını somut verilerle ortaya koymuştur.
</div>

<h2>Kaynakça</h2>
<ul>
  <li>Silberschatz, A., Galvin, P. B., &amp; Gagne, G. (2018). <em>Operating System Concepts</em> (10th ed.). Wiley. (Bölüm 6–8: Senkronizasyon Araçları ve Kilitlenmeler).</li>
  <li>Tanenbaum, A. S., &amp; Bos, H. (2023). <em>Modern Operating Systems</em> (5th ed.). Pearson. (Bölüm 2 &amp; 6: Süreçler, İş Parçacıkları ve Kilitlenme Analizi).</li>
  <li>IEEE &amp; The Open Group (2018). <em>POSIX.1-2017 (IEEE Std 1003.1)</em> — Threads, Condition Variables, Monotonic Clock ve Resource Usage Arayüzleri.</li>
  <li>Vitter, J. S. (1985). Random Sampling with a Reservoir. <em>ACM Transactions on Mathematical Software</em>, 11(1), 37–57.</li>
</ul>

</body>
</html>
"""


def pdf_sayfa_sayisi(pdf_yolu):
    """Ek kutuphane gerektirmeden PDF icindeki sayfa sayisini okur."""
    veri = Path(pdf_yolu).read_bytes()
    # Chrome PDF ciktilarinda /Type /Page (Pages haric) sayimi guvenilirdir
    import re
    eslesmeler = re.findall(rb"/Type\s*/Page\b", veri)
    return len(eslesmeler)


def main():
    parser = argparse.ArgumentParser(description="Teknik Rapor PDF ureticisi")
    parser.add_argument("--uyeler", nargs="+", default=["Semih Alıcı"],
                        help="Kapak sayfasinda gorunecek grup uyesi adlari")
    args = parser.parse_args()

    koku = Path(__file__).resolve().parent.parent
    csv_yolu = koku / "outputs" / "deney_sonuclari.csv"
    html_yolu = koku / "docs" / ".report_src.html"
    pdf_yolu = koku / "docs" / "REPORT.pdf"

    if not csv_yolu.exists():
        print(f"Hata: CSV bulunamadi: {csv_yolu}", file=sys.stderr)
        sys.exit(1)

    veriler = csv_yukle(csv_yolu)
    if len(veriler) < 5:
        print(f"Hata: 5 deney satiri bekleniyordu, bulunan: {len(veriler)}", file=sys.stderr)
        sys.exit(1)

    icerik = html_olustur(veriler, args.uyeler)
    html_yolu.write_text(icerik, encoding="utf-8")

    cmd = [
        CHROME_YOLU,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_yolu}",
        f"file://{html_yolu}",
    ]
    sonuc = subprocess.run(cmd, capture_output=True, text=True)
    if sonuc.returncode != 0:
        print("Chrome PDF uretim hatasi:", sonuc.stderr, file=sys.stderr)
        sys.exit(1)

    html_yolu.unlink(missing_ok=True)
    sayfa = pdf_sayfa_sayisi(pdf_yolu)
    print(f"Rapor olusturuldu: {pdf_yolu} ({sayfa} sayfa, {pdf_yolu.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
