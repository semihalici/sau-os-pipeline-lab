#!/usr/bin/env python3
"""
rapor_uret.py — Klasik LaTeX / IEEE akademik duzeninde, gercek deney CSV
verilerinden vektorel SVG diyagram ve grafikler iceren, HICBIR KAYNAK KODU
BARINDIRMAYAN 6-10 sayfalik teknik rapor (docs/REPORT.pdf) uretir.

Kullanim:
    python3 scripts/rapor_uret.py
    python3 scripts/rapor_uret.py --uyeler "Semih Alici" "Uye 2" "Uye 3"
"""

import argparse
import csv
import html
import re
import subprocess
import sys
from pathlib import Path

CHROME_YOLU = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def tr_sayi(val, ondalik=2):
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
    """Sekil 1: Akademik cizim stilinde katmanli sistem mimarisi."""
    return """
<svg viewBox="0 0 760 278" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">
  <defs>
    <marker id="ok" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1F2937"/>
    </marker>
    <marker id="ok-bordo" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#8B1E24"/>
    </marker>
  </defs>

  <rect x="2" y="2" width="756" height="274" rx="3" fill="#FFFFFF" stroke="#9CA3AF" stroke-width="0.9"/>

  <!-- Sol Sutun: Yapilandirma -> Lexer -> Orkestrator -->
  <rect x="18" y="20" width="144" height="58" rx="3" fill="#F3F4F6" stroke="#1B365D" stroke-width="1.2"/>
  <text x="90" y="40" text-anchor="middle" fill="#111827" font-size="10.5" font-weight="700">Yapılandırma (.cfg)</text>
  <text x="90" y="55" text-anchor="middle" fill="#374151" font-size="8.8">A[n], B[m], t:60</text>
  <text x="90" y="68" text-anchor="middle" fill="#374151" font-size="8.8">P&gt;A, A&gt;C, B&gt;C&gt;A</text>

  <rect x="18" y="102" width="144" height="68" rx="3" fill="#EEF2F7" stroke="#1B365D" stroke-width="1.2"/>
  <text x="90" y="122" text-anchor="middle" fill="#1B365D" font-size="10.5" font-weight="700">Mini Lexer &amp; Ayrıştırıcı</text>
  <text x="90" y="138" text-anchor="middle" fill="#374151" font-size="8.6">Sonlu durumlu token akışı,</text>
  <text x="90" y="151" text-anchor="middle" fill="#374151" font-size="8.6">3 geçişli kural doğrulaması</text>

  <rect x="18" y="194" width="144" height="62" rx="3" fill="#F9FAFB" stroke="#4B5563" stroke-width="1.1"/>
  <text x="90" y="214" text-anchor="middle" fill="#111827" font-size="10.5" font-weight="700">Ana Orkestratör</text>
  <text x="90" y="229" text-anchor="middle" fill="#374151" font-size="8.6">Yaşam döngüsü, SIGINT,</text>
  <text x="90" y="242" text-anchor="middle" fill="#374151" font-size="8.6">t süresi &amp; temiz kapanış</text>

  <line x1="90" y1="78" x2="90" y2="100" stroke="#1F2937" stroke-width="1.3" marker-end="url(#ok)"/>
  <line x1="90" y1="170" x2="90" y2="192" stroke="#1F2937" stroke-width="1.3" marker-end="url(#ok)"/>

  <!-- Orta Alan: Eszamanli Veri Hatti -->
  <rect x="182" y="20" width="356" height="164" rx="3" fill="#FAFAFA" stroke="#6B7280" stroke-dasharray="4 3" stroke-width="1"/>
  <text x="360" y="37" text-anchor="middle" fill="#1B365D" font-size="10.5" font-weight="700">Eşzamanlı Veri Hattı (POSIX İş Parçacıkları)</text>

  <rect x="194" y="52" width="80" height="48" rx="3" fill="#FFFFFF" stroke="#1B365D" stroke-width="1.2"/>
  <text x="234" y="72" text-anchor="middle" fill="#111827" font-size="10" font-weight="700">Üreticiler</text>
  <text x="234" y="87" text-anchor="middle" fill="#4B5563" font-size="8.6">P1, P2, ..., Pn</text>

  <rect x="296" y="48" width="128" height="56" rx="3" fill="#FEF9EB" stroke="#92400E" stroke-width="1.3"/>
  <text x="360" y="66" text-anchor="middle" fill="#78350F" font-size="8.8" font-weight="700">Monotonik Dairesel Kanal</text>
  <text x="360" y="80" text-anchor="middle" fill="#92400E" font-size="8.3">yazma / okuma imleci (A, B)</text>
  <text x="360" y="93" text-anchor="middle" fill="#78350F" font-size="7.9">İzlenen Kilit + 3 Koşul Değ.</text>

  <rect x="446" y="52" width="80" height="48" rx="3" fill="#FFFFFF" stroke="#1F6F54" stroke-width="1.2"/>
  <text x="486" y="72" text-anchor="middle" fill="#111827" font-size="10" font-weight="700">Tüketiciler</text>
  <text x="486" y="87" text-anchor="middle" fill="#4B5563" font-size="8.6">C1, C2, ..., Cm</text>

  <rect x="274" y="126" width="172" height="46" rx="3" fill="#F3F4F6" stroke="#374151" stroke-width="1.2"/>
  <text x="360" y="145" text-anchor="middle" fill="#111827" font-size="9.8" font-weight="700">Ara-İşleyiciler (B&gt;C&gt;A / A&gt;C&gt;B)</text>
  <text x="360" y="159" text-anchor="middle" fill="#4B5563" font-size="8.5">Ayrık Kilit veya Zıt Kilit Modu</text>

  <line x1="274" y1="76" x2="296" y2="76" stroke="#1F2937" stroke-width="1.4" marker-end="url(#ok)"/>
  <line x1="422" y1="76" x2="444" y2="76" stroke="#1F2937" stroke-width="1.4" marker-end="url(#ok)"/>
  <line x1="336" y1="104" x2="336" y2="124" stroke="#374151" stroke-width="1.3" marker-end="url(#ok)"/>
  <line x1="384" y1="126" x2="384" y2="106" stroke="#374151" stroke-width="1.3" marker-end="url(#ok)"/>

  <!-- Alt Orta: Log & Telemetri -->
  <rect x="182" y="200" width="170" height="56" rx="3" fill="#FFFFFF" stroke="#4B5563" stroke-width="1.1"/>
  <text x="267" y="221" text-anchor="middle" fill="#111827" font-size="10" font-weight="700">Tamponlu Olay Günlüğü</text>
  <text x="267" y="236" text-anchor="middle" fill="#4B5563" font-size="8.5">64 KB dosya tamponu, nedensel sıra</text>

  <rect x="368" y="200" width="170" height="56" rx="3" fill="#FFFFFF" stroke="#4B5563" stroke-width="1.1"/>
  <text x="453" y="221" text-anchor="middle" fill="#111827" font-size="10" font-weight="700">Telemetri &amp; Rezervuar</text>
  <text x="453" y="236" text-anchor="middle" fill="#4B5563" font-size="8.5">Algorithm R (p50/p95), CPU, CSV</text>

  <!-- Sag: Gozcu RAG/WFG -->
  <rect x="558" y="20" width="184" height="236" rx="3" fill="#FDF7F7" stroke="#8B1E24" stroke-width="1.3"/>
  <text x="650" y="40" text-anchor="middle" fill="#8B1E24" font-size="10.5" font-weight="700">Çift Katmanlı RAG/WFG Gözcü</text>
  <text x="650" y="54" text-anchor="middle" fill="#6B7280" font-size="8.5">(20 ms Periyodik Bağımsız İzleyici)</text>

  <rect x="572" y="66" width="156" height="48" rx="2" fill="#FFFFFF" stroke="#D1D5DB"/>
  <text x="650" y="84" text-anchor="middle" fill="#111827" font-size="9.2" font-weight="700">Katman 1: Kilit WFG</text>
  <text x="650" y="98" text-anchor="middle" fill="#4B5563" font-size="8.2">Grafik İndirgeme + Floyd Yürüyüşü</text>

  <rect x="572" y="124" width="156" height="48" rx="2" fill="#FFFFFF" stroke="#D1D5DB"/>
  <text x="650" y="142" text-anchor="middle" fill="#111827" font-size="9.2" font-weight="700">Katman 2: Kanal Döngüsü</text>
  <text x="650" y="156" text-anchor="middle" fill="#4B5563" font-size="8.2">Tampon doluluk indirgeme grafiği</text>

  <rect x="572" y="182" width="156" height="60" rx="2" fill="#FFFFFF" stroke="#D1D5DB"/>
  <text x="650" y="200" text-anchor="middle" fill="#111827" font-size="9.2" font-weight="700">Kurtarma &amp; Darboğaz</text>
  <text x="650" y="214" text-anchor="middle" fill="#4B5563" font-size="8.2">Dönen kurban geri çekilmesi</text>
  <text x="650" y="228" text-anchor="middle" fill="#4B5563" font-size="8.2">Uzun bloke &amp; kaynak çekişme izi</text>

  <line x1="162" y1="226" x2="180" y2="226" stroke="#1F2937" stroke-width="1.3" marker-end="url(#ok)"/>
  <line x1="538" y1="88" x2="556" y2="88" stroke="#1F2937" stroke-width="1.4" marker-end="url(#ok)"/>
  <line x1="558" y1="152" x2="540" y2="152" stroke="#8B1E24" stroke-width="1.4" stroke-dasharray="4 2" marker-end="url(#ok-bordo)"/>
  <line x1="340" y1="184" x2="290" y2="198" stroke="#4B5563" stroke-width="1.2" marker-end="url(#ok)"/>
  <line x1="390" y1="184" x2="438" y2="198" stroke="#4B5563" stroke-width="1.2" marker-end="url(#ok)"/>
</svg>
"""


def svg_senkronizasyon_diyagram():
    """Sekil 2: Izlenebilir kilit ve kosul degiskeni durum diyagrami (akademik stil)."""
    return """
<svg viewBox="0 0 760 218" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">
  <defs>
    <marker id="ok2" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1F2937"/>
    </marker>
    <marker id="ok2-bordo" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#8B1E24"/>
    </marker>
  </defs>
  <rect x="2" y="2" width="756" height="214" rx="3" fill="#FFFFFF" stroke="#9CA3AF" stroke-width="0.9"/>

  <rect x="20" y="74" width="112" height="50" rx="22" fill="#EEF2F7" stroke="#1B365D" stroke-width="1.3"/>
  <text x="76" y="96" text-anchor="middle" fill="#1B365D" font-size="10" font-weight="700">ÇALIŞIYOR</text>
  <text x="76" y="110" text-anchor="middle" fill="#374151" font-size="8.4">Üretim / Hesaplama</text>

  <rect x="176" y="22" width="146" height="52" rx="3" fill="#FEF9EB" stroke="#92400E" stroke-width="1.3"/>
  <text x="249" y="43" text-anchor="middle" fill="#78350F" font-size="10" font-weight="700">KİLİT BEKLİYOR</text>
  <text x="249" y="57" text-anchor="middle" fill="#92400E" font-size="8.4">RAG: T → Kilit:X kenarı</text>

  <rect x="374" y="74" width="144" height="50" rx="3" fill="#EDF7F2" stroke="#1F6F54" stroke-width="1.4"/>
  <text x="446" y="96" text-anchor="middle" fill="#14532D" font-size="10" font-weight="700">KRİTİK BÖLGE</text>
  <text x="446" y="110" text-anchor="middle" fill="#1F6F54" font-size="8.4">RAG: Kilit:X → T (Sahip)</text>

  <rect x="176" y="138" width="146" height="52" rx="3" fill="#F3F4F6" stroke="#374151" stroke-width="1.3"/>
  <text x="249" y="159" text-anchor="middle" fill="#111827" font-size="10" font-weight="700">TAMPON BEKLİYOR</text>
  <text x="249" y="173" text-anchor="middle" fill="#4B5563" font-size="8.4">Dolu / Boş Koşul Değişkeni</text>

  <rect x="578" y="22" width="160" height="52" rx="3" fill="#FDF2F2" stroke="#8B1E24" stroke-width="1.3"/>
  <text x="658" y="43" text-anchor="middle" fill="#8B1E24" font-size="10" font-weight="700">KURBAN GERİ ÇEKİLME</text>
  <text x="658" y="57" text-anchor="middle" fill="#7F1D1D" font-size="8.4">İlk kilit bırakılır + kısa bekleme</text>

  <rect x="578" y="138" width="160" height="52" rx="3" fill="#F9FAFB" stroke="#4B5563" stroke-width="1.2"/>
  <text x="658" y="159" text-anchor="middle" fill="#111827" font-size="10" font-weight="700">KİLİDİ BIRAK &amp; UYANDIR</text>
  <text x="658" y="173" text-anchor="middle" fill="#374151" font-size="8.4">Koşul değişkenleri sinyallenir</text>

  <path d="M 108 74 L 174 50" stroke="#1F2937" stroke-width="1.3" marker-end="url(#ok2)"/>
  <text x="118" y="46" fill="#374151" font-size="8">Kilit doluysa</text>

  <path d="M 132 99 L 372 99" stroke="#1F2937" stroke-width="1.3" marker-end="url(#ok2)"/>
  <text x="252" y="93" text-anchor="middle" fill="#1F6F54" font-size="8.1" font-weight="600">Kilit boştaysa doğrudan al</text>

  <path d="M 322 50 L 394 74" stroke="#1F2937" stroke-width="1.3" marker-end="url(#ok2)"/>
  <text x="368" y="51" fill="#374151" font-size="8">Serbest kaldı</text>

  <path d="M 322 42 L 576 42" stroke="#8B1E24" stroke-width="1.4" stroke-dasharray="4 2" marker-end="url(#ok2-bordo)"/>
  <text x="449" y="35" text-anchor="middle" fill="#8B1E24" font-size="8.1" font-weight="600">Gözcü indirgeme + Floyd döngüsü buldu (Kurban)</text>

  <path d="M 414 124 L 324 158" stroke="#1F2937" stroke-width="1.3" marker-end="url(#ok2)"/>
  <text x="396" y="153" fill="#374151" font-size="8">Tampon dolu/boş</text>
  <text x="396" y="164" fill="#374151" font-size="8">(kilidi atomik bırak)</text>

  <path d="M 176 164 L 100 126" stroke="#1F2937" stroke-width="1.3" marker-end="url(#ok2)"/>
  <text x="110" y="162" fill="#374151" font-size="8">Sinyal geldi</text>

  <path d="M 518 112 L 576 152" stroke="#1F2937" stroke-width="1.3" marker-end="url(#ok2)"/>
  <text x="562" y="123" fill="#1F6F54" font-size="8">Ekle / Çıkar</text>

  <path d="M 658 190 L 658 205 L 76 205 L 76 126" fill="none" stroke="#4B5563" stroke-width="1.2" marker-end="url(#ok2)"/>
  <text x="366" y="201" text-anchor="middle" fill="#4B5563" font-size="8">İşlem tamamlandı / sonraki çevrim</text>
</svg>
"""


def svg_rag_wfg_diyagram():
    """Sekil 3: Grafik Indirgeme (Sink Peeling) + Floyd Kaplumbaga-Tavsan dongu cikarimi."""
    return """
<svg viewBox="0 0 760 226" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">
  <defs>
    <marker id="ok3-lacivert" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1B365D"/>
    </marker>
    <marker id="ok3-bordo" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#8B1E24"/>
    </marker>
  </defs>
  <rect x="2" y="2" width="756" height="222" rx="3" fill="#FFFFFF" stroke="#9CA3AF" stroke-width="0.9"/>

  <!-- Panel 1: RAG -->
  <rect x="16" y="16" width="234" height="194" rx="2" fill="#FAFAFA" stroke="#D1D5DB"/>
  <text x="133" y="34" text-anchor="middle" fill="#1B365D" font-size="10.2" font-weight="700">1. Kaynak Tahsis Grafiği (RAG)</text>

  <circle cx="64" cy="96" r="22" fill="#EEF2F7" stroke="#1B365D" stroke-width="1.4"/>
  <text x="64" y="100" text-anchor="middle" fill="#1B365D" font-size="10.5" font-weight="700">C1</text>

  <circle cx="202" cy="96" r="22" fill="#EEF2F7" stroke="#1B365D" stroke-width="1.4"/>
  <text x="202" y="100" text-anchor="middle" fill="#1B365D" font-size="10.5" font-weight="700">C3</text>

  <rect x="103" y="50" width="60" height="28" rx="2" fill="#FEF9EB" stroke="#92400E" stroke-width="1.3"/>
  <text x="133" y="68" text-anchor="middle" fill="#78350F" font-size="9.2" font-weight="700">Kilit:A</text>

  <rect x="103" y="126" width="60" height="28" rx="2" fill="#FEF9EB" stroke="#92400E" stroke-width="1.3"/>
  <text x="133" y="144" text-anchor="middle" fill="#78350F" font-size="9.2" font-weight="700">Kilit:B</text>

  <line x1="103" y1="66" x2="84" y2="81" stroke="#1B365D" stroke-width="1.6" marker-end="url(#ok3-lacivert)"/>
  <line x1="163" y1="138" x2="183" y2="114" stroke="#1B365D" stroke-width="1.6" marker-end="url(#ok3-lacivert)"/>
  <line x1="82" y1="112" x2="103" y2="133" stroke="#8B1E24" stroke-width="1.6" stroke-dasharray="4 2" marker-end="url(#ok3-bordo)"/>
  <line x1="183" y1="80" x2="164" y2="67" stroke="#8B1E24" stroke-width="1.6" stroke-dasharray="4 2" marker-end="url(#ok3-bordo)"/>

  <text x="133" y="179" text-anchor="middle" fill="#1B365D" font-size="8.4">Düz ok: Tahsis kenarı (R → T)</text>
  <text x="133" y="193" text-anchor="middle" fill="#8B1E24" font-size="8.4">Kesikli ok: Bekleyen istek (T → R)</text>

  <!-- Panel 2: Grafik Indirgeme + Floyd -->
  <rect x="264" y="16" width="244" height="194" rx="2" fill="#FDF7F7" stroke="#E5C5C7"/>
  <text x="386" y="34" text-anchor="middle" fill="#8B1E24" font-size="10.2" font-weight="700">2. İndirgeme (Peeling) + Floyd</text>

  <!-- Soyulan kuyruk dugumu ornegi -->
  <circle cx="300" cy="70" r="15" fill="#F3F4F6" stroke="#9CA3AF" stroke-dasharray="3 2"/>
  <text x="300" y="73" text-anchor="middle" fill="#6B7280" font-size="8.5">P1</text>
  <line x1="315" y1="76" x2="334" y2="92" stroke="#9CA3AF" stroke-width="1.2" stroke-dasharray="3 2" marker-end="url(#ok3-lacivert)"/>
  <text x="299" y="102" text-anchor="middle" fill="#6B7280" font-size="7.4">dışlandı</text>

  <circle cx="352" cy="108" r="21" fill="#FCEAEA" stroke="#8B1E24" stroke-width="1.6"/>
  <text x="352" y="112" text-anchor="middle" fill="#8B1E24" font-size="10.5" font-weight="700">C1</text>

  <circle cx="460" cy="108" r="21" fill="#FCEAEA" stroke="#8B1E24" stroke-width="1.6"/>
  <text x="460" y="112" text-anchor="middle" fill="#8B1E24" font-size="10.5" font-weight="700">C3</text>

  <path d="M 372 96 Q 406 72 440 96" fill="none" stroke="#8B1E24" stroke-width="1.7" marker-end="url(#ok3-bordo)"/>
  <text x="406" y="79" text-anchor="middle" fill="#8B1E24" font-size="8.2" font-weight="700">Kilit:B</text>

  <path d="M 440 120 Q 406 144 372 120" fill="none" stroke="#8B1E24" stroke-width="1.7" marker-end="url(#ok3-bordo)"/>
  <text x="406" y="148" text-anchor="middle" fill="#8B1E24" font-size="8.2" font-weight="700">Kilit:A</text>

  <text x="386" y="177" text-anchor="middle" fill="#374151" font-size="8.2">Çıkış derecesi 0 düğümler elenir; kalan</text>
  <text x="386" y="191" text-anchor="middle" fill="#8B1E24" font-size="8.2" font-weight="600">alt-grafikte Floyd yalnızca saf döngüyü çıkarır</text>

  <!-- Panel 3: Katman 2 Kanal Dongusu -->
  <rect x="522" y="16" width="222" height="194" rx="2" fill="#FAFAFA" stroke="#D1D5DB"/>
  <text x="633" y="34" text-anchor="middle" fill="#1B365D" font-size="10.2" font-weight="700">3. Katman 2: Tampon Döngüsü</text>

  <rect x="540" y="84" width="66" height="42" rx="3" fill="#EEF2F7" stroke="#1B365D" stroke-width="1.4"/>
  <text x="573" y="102" text-anchor="middle" fill="#1B365D" font-size="10" font-weight="700">A [DOLU]</text>
  <text x="573" y="116" text-anchor="middle" fill="#4B5563" font-size="8.2">5 / 5 öğe</text>

  <rect x="660" y="84" width="66" height="42" rx="3" fill="#EEF2F7" stroke="#1B365D" stroke-width="1.4"/>
  <text x="693" y="102" text-anchor="middle" fill="#1B365D" font-size="10" font-weight="700">B [DOLU]</text>
  <text x="693" y="116" text-anchor="middle" fill="#4B5563" font-size="8.2">5 / 5 öğe</text>

  <path d="M 606 94 Q 633 74 658 94" fill="none" stroke="#8B1E24" stroke-width="1.6" marker-end="url(#ok3-bordo)"/>
  <text x="633" y="78" text-anchor="middle" fill="#374151" font-size="8">A&gt;C&gt;B bloke</text>

  <path d="M 660 116 Q 633 136 608 116" fill="none" stroke="#8B1E24" stroke-width="1.6" marker-end="url(#ok3-bordo)"/>
  <text x="633" y="139" text-anchor="middle" fill="#374151" font-size="8">B&gt;C&gt;A bloke</text>

  <text x="633" y="168" text-anchor="middle" fill="#374151" font-size="8.2">Aktif boşaltıcı yoksa (dolu döngüsü)</text>
  <text x="633" y="182" text-anchor="middle" fill="#374151" font-size="8.2">Tampon-Düzeyi Kilitlenme bildirilir;</text>
  <text x="633" y="196" text-anchor="middle" fill="#1F6F54" font-size="8.2" font-weight="600">boş bekleme = darboğaz (0 yanlış pozitif)</text>
</svg>
"""


def svg_verim_ve_cekisme(veriler):
    """Sekil 4: Verim ve Kilit Cekisme / Tampon Doluluk (sade akademik palet)."""
    kisa = ["D1: Düşük", "D2: Yüksek", "D3: Kilitl.", "D4: Darboğaz", "D5: Döngüsel"]
    renkler = ["#1B365D", "#1F6F54", "#8B1E24", "#92400E", "#4B5563"]

    w, h = 760, 236
    maks_v = max(d["uretim_verim_sn"] for d in veriler) * 1.15
    parcalar = [f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    parcalar.append(f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="2" fill="#FFFFFF" stroke="#9CA3AF" stroke-width="0.8"/>')

    parcalar.append('<text x="194" y="22" text-anchor="middle" fill="#111827" font-size="10.8" font-weight="700">(a) Sistem Verimi / Throughput (Üretim Öğe / sn)</text>')
    sol_x0, sol_y0, sol_w, sol_h = 46, 38, 316, 146
    for tick in [0, 200, 400, 600, 800]:
        y = sol_y0 + sol_h - (tick / maks_v) * sol_h
        parcalar.append(f'<line x1="{sol_x0}" y1="{y:.1f}" x2="{sol_x0+sol_w}" y2="{y:.1f}" stroke="#E5E7EB" stroke-width="0.9"/>')
        parcalar.append(f'<text x="{sol_x0-6}" y="{y+3:.1f}" text-anchor="end" fill="#4B5563" font-size="8.3">{tick}</text>')
    parcalar.append(f'<line x1="{sol_x0}" y1="{sol_y0}" x2="{sol_x0}" y2="{sol_y0+sol_h}" stroke="#374151" stroke-width="1"/>')
    parcalar.append(f'<line x1="{sol_x0}" y1="{sol_y0+sol_h}" x2="{sol_x0+sol_w}" y2="{sol_y0+sol_h}" stroke="#374151" stroke-width="1"/>')

    bar_w = 38
    adim = sol_w / 5.0
    for i, d in enumerate(veriler):
        val = d["uretim_verim_sn"]
        bh = max(3.0, (val / maks_v) * sol_h)
        bx = sol_x0 + i * adim + (adim - bar_w) / 2.0
        by = sol_y0 + sol_h - bh
        parcalar.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{bh:.1f}" fill="{renkler[i]}"/>')
        parcalar.append(f'<text x="{bx+bar_w/2:.1f}" y="{by-5:.1f}" text-anchor="middle" fill="#111827" font-size="8.6" font-weight="700">{tr_sayi(val,1)}</text>')
        parcalar.append(f'<text x="{bx+bar_w/2:.1f}" y="{sol_y0+sol_h+15}" text-anchor="middle" fill="#374151" font-size="8.4">{kisa[i]}</text>')

    parcalar.append('<line x1="382" y1="16" x2="382" y2="220" stroke="#D1D5DB" stroke-width="0.9"/>')

    parcalar.append('<text x="572" y="22" text-anchor="middle" fill="#111827" font-size="10.8" font-weight="700">(b) Kilit Çekişme Oranı (%) ve Tampon Doluluğu (%)</text>')
    sag_x0, sag_y0, sag_w, sag_h = 424, 38, 316, 146
    for tick in [0, 25, 50, 75, 100]:
        y = sag_y0 + sag_h - (tick / 100.0) * sag_h
        parcalar.append(f'<line x1="{sag_x0}" y1="{y:.1f}" x2="{sag_x0+sag_w}" y2="{y:.1f}" stroke="#E5E7EB" stroke-width="0.9"/>')
        parcalar.append(f'<text x="{sag_x0-6}" y="{y+3:.1f}" text-anchor="end" fill="#4B5563" font-size="8.3">%{tick}</text>')
    parcalar.append(f'<line x1="{sag_x0}" y1="{sag_y0}" x2="{sag_x0}" y2="{sag_y0+sag_h}" stroke="#374151" stroke-width="1"/>')
    parcalar.append(f'<line x1="{sag_x0}" y1="{sag_y0+sag_h}" x2="{sag_x0+sag_w}" y2="{sag_y0+sag_h}" stroke="#374151" stroke-width="1"/>')

    adim2 = sag_w / 5.0
    bw2 = 18
    for i, d in enumerate(veriler):
        cx = sag_x0 + i * adim2 + adim2 / 2.0
        v_cek = d["cekisme_orani_yuzde"]
        v_dol = d["ort_tampon_doluluk_yuzde"]
        h_cek = max(2.5, (v_cek / 100.0) * sag_h)
        h_dol = max(2.5, (v_dol / 100.0) * sag_h)
        parcalar.append(f'<rect x="{cx-bw2-1.5:.1f}" y="{sag_y0+sag_h-h_cek:.1f}" width="{bw2}" height="{h_cek:.1f}" fill="#8B1E24"/>')
        parcalar.append(f'<rect x="{cx+1.5:.1f}" y="{sag_y0+sag_h-h_dol:.1f}" width="{bw2}" height="{h_dol:.1f}" fill="#1B365D"/>')
        parcalar.append(f'<text x="{cx-bw2/2-1.5:.1f}" y="{sag_y0+sag_h-h_cek-4:.1f}" text-anchor="middle" fill="#8B1E24" font-size="7.6" font-weight="700">{tr_sayi(v_cek,1)}</text>')
        parcalar.append(f'<text x="{cx+bw2/2+1.5:.1f}" y="{sag_y0+sag_h-h_dol-4:.1f}" text-anchor="middle" fill="#1B365D" font-size="7.6" font-weight="700">{tr_sayi(v_dol,1)}</text>')
        parcalar.append(f'<text x="{cx:.1f}" y="{sag_y0+sag_h+15}" text-anchor="middle" fill="#374151" font-size="8.4">{kisa[i]}</text>')

    parcalar.append('<rect x="468" y="210" width="9" height="9" fill="#8B1E24"/>')
    parcalar.append('<text x="482" y="218" fill="#374151" font-size="8.4">Kilit Çekişmesi (%)</text>')
    parcalar.append('<rect x="596" y="210" width="9" height="9" fill="#1B365D"/>')
    parcalar.append('<text x="610" y="218" fill="#374151" font-size="8.4">Ort. Tampon Doluluğu (%)</text>')
    parcalar.append('</svg>')
    return "\n".join(parcalar)


def svg_bekleme_ve_bloke(veriler):
    """Sekil 5: Bekleme Sureleri (ms) ve Bloke Orani (%) + CPU."""
    kisa = ["D1: Düşük", "D2: Yüksek", "D3: Kilitl.", "D4: Darboğaz", "D5: Döngüsel"]
    w, h = 760, 238

    parcalar = [f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    parcalar.append(f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="2" fill="#FFFFFF" stroke="#9CA3AF" stroke-width="0.8"/>')

    parcalar.append('<text x="194" y="22" text-anchor="middle" fill="#111827" font-size="10.8" font-weight="700">(a) Ortalama ve p95 Bekleme Süresi (ms)</text>')
    sx0, sy0, sw, sh = 46, 38, 316, 144
    maks_ms = max(d["p95_bekleme_ms"] for d in veriler) * 1.12
    for tick in [0, 200, 400, 600, 800]:
        if tick > maks_ms:
            continue
        y = sy0 + sh - (tick / maks_ms) * sh
        parcalar.append(f'<line x1="{sx0}" y1="{y:.1f}" x2="{sx0+sw}" y2="{y:.1f}" stroke="#E5E7EB" stroke-width="0.9"/>')
        parcalar.append(f'<text x="{sx0-6}" y="{y+3:.1f}" text-anchor="end" fill="#4B5563" font-size="8.3">{tick}</text>')
    parcalar.append(f'<line x1="{sx0}" y1="{sy0}" x2="{sx0}" y2="{sy0+sh}" stroke="#374151" stroke-width="1"/>')
    parcalar.append(f'<line x1="{sx0}" y1="{sy0+sh}" x2="{sx0+sw}" y2="{sy0+sh}" stroke="#374151" stroke-width="1"/>')

    adim = sw / 5.0
    bw = 18
    for i, d in enumerate(veriler):
        cx = sx0 + i * adim + adim / 2.0
        v_ort = d["ort_bekleme_ms"]
        v_p95 = d["p95_bekleme_ms"]
        h_ort = max(2.5, (v_ort / maks_ms) * sh)
        h_p95 = max(2.5, (v_p95 / maks_ms) * sh)
        parcalar.append(f'<rect x="{cx-bw-1.5:.1f}" y="{sy0+sh-h_ort:.1f}" width="{bw}" height="{h_ort:.1f}" fill="#1B365D"/>')
        parcalar.append(f'<rect x="{cx+1.5:.1f}" y="{sy0+sh-h_p95:.1f}" width="{bw}" height="{h_p95:.1f}" fill="#B45309"/>')
        lbl_ort = tr_sayi(v_ort, 1) if v_ort >= 1 else tr_sayi(v_ort, 2)
        lbl_p95 = tr_sayi(v_p95, 0) if v_p95 >= 10 else tr_sayi(v_p95, 1)
        parcalar.append(f'<text x="{cx-bw/2-1.5:.1f}" y="{sy0+sh-h_ort-4:.1f}" text-anchor="middle" fill="#1B365D" font-size="7.5" font-weight="700">{lbl_ort}</text>')
        parcalar.append(f'<text x="{cx+bw/2+1.5:.1f}" y="{sy0+sh-h_p95-4:.1f}" text-anchor="middle" fill="#92400E" font-size="7.5" font-weight="700">{lbl_p95}</text>')
        parcalar.append(f'<text x="{cx:.1f}" y="{sy0+sh+15}" text-anchor="middle" fill="#374151" font-size="8.4">{kisa[i]}</text>')

    parcalar.append('<rect x="82" y="210" width="9" height="9" fill="#1B365D"/>')
    parcalar.append('<text x="96" y="218" fill="#374151" font-size="8.4">Ortalama Bekleme (ms)</text>')
    parcalar.append('<rect x="226" y="210" width="9" height="9" fill="#B45309"/>')
    parcalar.append('<text x="240" y="218" fill="#374151" font-size="8.4">p95 Bekleme (ms)</text>')

    parcalar.append('<line x1="382" y1="16" x2="382" y2="220" stroke="#D1D5DB" stroke-width="0.9"/>')

    parcalar.append('<text x="572" y="22" text-anchor="middle" fill="#111827" font-size="10.8" font-weight="700">(b) İş Parçacığı Bloke Oranı (%) ve CPU Kullanımı</text>')
    rx0, ry0, rw, rh = 424, 38, 316, 144
    for tick in [0, 25, 50, 75, 100]:
        y = ry0 + rh - (tick / 100.0) * rh
        parcalar.append(f'<line x1="{rx0}" y1="{y:.1f}" x2="{rx0+rw}" y2="{y:.1f}" stroke="#E5E7EB" stroke-width="0.9"/>')
        parcalar.append(f'<text x="{rx0-6}" y="{y+3:.1f}" text-anchor="end" fill="#4B5563" font-size="8.3">%{tick}</text>')
    parcalar.append(f'<line x1="{rx0}" y1="{ry0}" x2="{rx0}" y2="{ry0+rh}" stroke="#374151" stroke-width="1"/>')
    parcalar.append(f'<line x1="{rx0}" y1="{ry0+rh}" x2="{rx0+rw}" y2="{ry0+rh}" stroke="#374151" stroke-width="1"/>')

    renk_blk = ["#1F6F54", "#1F6F54", "#8B1E24", "#B45309", "#4B5563"]
    adim2 = rw / 5.0
    bw2 = 36
    for i, d in enumerate(veriler):
        val = d["bloke_orani_yuzde"]
        bh = max(3.0, (val / 100.0) * rh)
        bx = rx0 + i * adim2 + (adim2 - bw2) / 2.0
        by = ry0 + rh - bh
        parcalar.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw2}" height="{bh:.1f}" fill="{renk_blk[i]}"/>')
        lbl_blk = tr_sayi(val, 2) if val < 1.0 else tr_sayi(val, 1)
        parcalar.append(f'<text x="{bx+bw2/2:.1f}" y="{by-5:.1f}" text-anchor="middle" fill="#111827" font-size="8.4" font-weight="700">%{lbl_blk}</text>')
        parcalar.append(f'<text x="{bx+bw2/2:.1f}" y="{ry0+rh+15}" text-anchor="middle" fill="#374151" font-size="8.4">{kisa[i]}</text>')
        parcalar.append(f'<text x="{bx+bw2/2:.1f}" y="{ry0+rh+28}" text-anchor="middle" fill="#6B7280" font-size="7.6">CPU %{tr_sayi(d["cpu_yuzde"],2)}</text>')

    parcalar.append('</svg>')
    return "\n".join(parcalar)


def svg_deney5_akis_ve_deney3_kurban():
    """Sekil 6: Deney 3 kurban adaleti ve Deney 5 akis korunumu."""
    return """
<svg viewBox="0 0 760 212" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">
  <defs>
    <marker id="ok6" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1B365D"/>
    </marker>
  </defs>
  <rect x="1" y="1" width="758" height="210" rx="2" fill="#FFFFFF" stroke="#9CA3AF" stroke-width="0.8"/>

  <text x="188" y="22" text-anchor="middle" fill="#111827" font-size="10.6" font-weight="700">(a) Deney 3 Kurban Seçimi Adaleti (2.409 Kurtarma)</text>
  <line x1="56" y1="162" x2="344" y2="162" stroke="#374151" stroke-width="1"/>
  <line x1="56" y1="42" x2="56" y2="162" stroke="#374151" stroke-width="1"/>
  <line x1="56" y1="42" x2="344" y2="42" stroke="#E5E7EB" stroke-width="0.9"/>
  <line x1="56" y1="82" x2="344" y2="82" stroke="#E5E7EB" stroke-width="0.9"/>
  <line x1="56" y1="122" x2="344" y2="122" stroke="#E5E7EB" stroke-width="0.9"/>
  <text x="50" y="45" text-anchor="end" fill="#4B5563" font-size="8.2">750</text>
  <text x="50" y="85" text-anchor="end" fill="#4B5563" font-size="8.2">500</text>
  <text x="50" y="125" text-anchor="end" fill="#4B5563" font-size="8.2">250</text>
  <text x="50" y="165" text-anchor="end" fill="#4B5563" font-size="8.2">0</text>

  <line x1="56" y1="65.6" x2="344" y2="65.6" stroke="#6B7280" stroke-width="1.1" stroke-dasharray="4 3"/>

  <rect x="76"  y="63.8" width="44" height="98.2" fill="#8B1E24"/>
  <text x="98"  y="56" text-anchor="middle" fill="#111827" font-size="8.6" font-weight="700">614</text>
  <text x="98"  y="177" text-anchor="middle" fill="#374151" font-size="8.5">C1 (A→B)</text>

  <rect x="144" y="66.6" width="44" height="95.4" fill="#A43A40"/>
  <text x="166" y="59" text-anchor="middle" fill="#111827" font-size="8.6" font-weight="700">596</text>
  <text x="166" y="177" text-anchor="middle" fill="#374151" font-size="8.5">C2 (A→B)</text>

  <rect x="212" y="62.0" width="44" height="100.0" fill="#1B365D"/>
  <text x="234" y="54" text-anchor="middle" fill="#111827" font-size="8.6" font-weight="700">625</text>
  <text x="234" y="177" text-anchor="middle" fill="#374151" font-size="8.5">C3 (B→A)</text>

  <rect x="280" y="70.2" width="44" height="91.8" fill="#365985"/>
  <text x="302" y="61" text-anchor="middle" fill="#111827" font-size="8.6" font-weight="700">574</text>
  <text x="302" y="177" text-anchor="middle" fill="#374151" font-size="8.5">C4 (B→A)</text>

  <text x="198" y="196" text-anchor="middle" fill="#4B5563" font-size="8.2">İdeal ortalama: 602,3 (±%4,6 sapma — açlık gözlenmedi)</text>

  <line x1="378" y1="16" x2="378" y2="198" stroke="#D1D5DB" stroke-width="0.9"/>

  <text x="568" y="22" text-anchor="middle" fill="#111827" font-size="10.6" font-weight="700">(b) Deney 5 Döngüsel Akış Korunumu (60 sn)</text>

  <rect x="396" y="84" width="76" height="42" rx="3" fill="#EEF2F7" stroke="#1B365D" stroke-width="1.2"/>
  <text x="434" y="102" text-anchor="middle" fill="#1B365D" font-size="9.2" font-weight="700">P1, P2</text>
  <text x="434" y="116" text-anchor="middle" fill="#374151" font-size="8.2">905 giriş</text>

  <rect x="510" y="80" width="84" height="50" rx="3" fill="#FEF9EB" stroke="#92400E" stroke-width="1.3"/>
  <text x="552" y="100" text-anchor="middle" fill="#78350F" font-size="9.8" font-weight="700">Tampon A[5]</text>
  <text x="552" y="115" text-anchor="middle" fill="#92400E" font-size="8.2">1.820 öğe (2,01×)</text>

  <rect x="656" y="84" width="84" height="42" rx="3" fill="#EDF7F2" stroke="#1F6F54" stroke-width="1.2"/>
  <text x="698" y="102" text-anchor="middle" fill="#14532D" font-size="9.2" font-weight="700">C9, C10</text>
  <text x="698" y="116" text-anchor="middle" fill="#1F6F54" font-size="8.2">904 çıkış</text>

  <rect x="510" y="154" width="84" height="38" rx="3" fill="#F3F4F6" stroke="#374151" stroke-width="1.3"/>
  <text x="552" y="170" text-anchor="middle" fill="#111827" font-size="9.5" font-weight="700">Tampon B[5]</text>
  <text x="552" y="184" text-anchor="middle" fill="#4B5563" font-size="8.2">915 döngü</text>

  <line x1="472" y1="105" x2="508" y2="105" stroke="#1B365D" stroke-width="1.5" marker-end="url(#ok6)"/>
  <line x1="594" y1="105" x2="654" y2="105" stroke="#1B365D" stroke-width="1.5" marker-end="url(#ok6)"/>
  <line x1="532" y1="130" x2="532" y2="152" stroke="#374151" stroke-width="1.5" marker-end="url(#ok6)"/>
  <text x="488" y="146" text-anchor="middle" fill="#374151" font-size="8">C1, C2 (915)</text>
  <line x1="572" y1="154" x2="572" y2="132" stroke="#374151" stroke-width="1.5" marker-end="url(#ok6)"/>
  <text x="634" y="146" text-anchor="middle" fill="#374151" font-size="8">C3..C8 (915)</text>

  <text x="568" y="60" text-anchor="middle" fill="#1F6F54" font-size="8.4" font-weight="600">Teorik geometrik seri 1 + 1/2 + 1/4 + ... = 2,00× | Ölçülen: 2,011×</text>
</svg>
"""


def html_olustur(veriler, uyeler):
    d1, d2, d3, d4, d5 = veriler[0], veriler[1], veriler[2], veriler[3], veriler[4]
    olcek = d2["uretim_verim_sn"] / d1["uretim_verim_sn"]

    uye_satirlari = "\n".join(
        f"<tr><td style='width:38px; text-align:center;'>{i+1}</td><td>{html.escape(u)}</td></tr>"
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
    margin: 18mm 18mm 18mm 18mm;
    @top-left {{
      content: "Sakarya Üniversitesi — Bilgisayar Mühendisliği Bölümü";
      font-family: Georgia, "Times New Roman", serif;
      font-size: 8pt;
      font-style: italic;
      color: #4B5563;
      border-bottom: 0.5pt solid #9CA3AF;
      padding-bottom: 3pt;
    }}
    @top-right {{
      content: "2026–2027 Güz • İşletim Sistemleri Projesi";
      font-family: Georgia, "Times New Roman", serif;
      font-size: 8pt;
      font-style: italic;
      color: #4B5563;
      border-bottom: 0.5pt solid #9CA3AF;
      padding-bottom: 3pt;
    }}
    @bottom-center {{
      content: "— " counter(page) " —";
      font-family: Georgia, "Times New Roman", serif;
      font-size: 8.8pt;
      color: #1F2937;
    }}
  }}
  @page :first {{
    margin: 22mm 22mm 22mm 22mm;
    @top-left {{ content: none; }}
    @top-right {{ content: none; }}
    @bottom-center {{ content: none; }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: Georgia, "Times New Roman", Times, serif;
    font-size: 9.6pt;
    line-height: 1.48;
    color: #111827;
    margin: 0;
    padding: 0;
  }}

  /* Klasik Akademik Beyaz Kapak Sayfasi (LaTeX / IEEE stili) */
  .kapak {{
    min-height: 248mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
  }}
  .kapak-kurum {{
    text-align: center;
    border-top: 2.2pt solid #1B365D;
    border-bottom: 0.8pt solid #1B365D;
    padding: 14px 0 12px 0;
  }}
  .kapak-uni {{
    font-size: 15pt;
    font-weight: 700;
    letter-spacing: 1.2px;
    color: #1B365D;
  }}
  .kapak-fak {{
    font-size: 11pt;
    color: #374151;
    margin-top: 4px;
  }}
  .kapak-donem {{
    font-size: 10pt;
    color: #4B5563;
    margin-top: 6px;
    font-style: italic;
  }}
  .kapak-merkez {{
    text-align: center;
    padding: 22px 10px;
  }}
  .kapak-tur {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    font-size: 9pt;
    letter-spacing: 2.2px;
    text-transform: uppercase;
    color: #8B1E24;
    font-weight: 700;
    margin-bottom: 12px;
  }}
  .kapak-baslik {{
    font-size: 20.5pt;
    line-height: 1.28;
    font-weight: 700;
    color: #111827;
    margin: 0 auto 14px auto;
    max-width: 155mm;
  }}
  .kapak-cizgi {{
    width: 65mm;
    height: 1.5pt;
    background: #1B365D;
    margin: 0 auto 16px auto;
  }}
  .kapak-ozet {{
    font-size: 9.6pt;
    line-height: 1.55;
    color: #374151;
    text-align: justify;
    margin: 0 auto;
    max-width: 150mm;
    border-top: 0.6pt solid #D1D5DB;
    border-bottom: 0.6pt solid #D1D5DB;
    padding: 12px 6px;
  }}
  .kapak-ozet-baslik {{
    text-align: center;
    font-weight: 700;
    font-size: 9.8pt;
    color: #1B365D;
    margin-bottom: 5px;
    text-transform: uppercase;
    letter-spacing: 0.8px;
  }}
  .kapak-alt {{
    margin-top: 10mm;
  }}
  table.kapak-bilgi {{
    width: 100%;
    border-collapse: collapse;
    font-size: 9.6pt;
    margin-bottom: 14px;
  }}
  table.kapak-bilgi th {{
    text-align: left;
    border-top: 1.4pt solid #1B365D;
    border-bottom: 0.7pt solid #1B365D;
    padding: 6px 8px;
    color: #1B365D;
    font-size: 9.2pt;
  }}
  table.kapak-bilgi td {{
    padding: 6px 8px;
    border-bottom: 0.5pt solid #D1D5DB;
    color: #111827;
  }}
  .kapak-alt-not {{
    display: flex;
    justify-content: space-between;
    font-size: 9pt;
    color: #374151;
    border-top: 1.4pt solid #1B365D;
    padding-top: 8px;
  }}

  /* Bolum Basliklari (Klasik Numarali Akademik Stil) */
  h1 {{
    font-size: 13pt;
    color: #1B365D;
    border-bottom: 1pt solid #1B365D;
    padding-bottom: 2.5px;
    margin: 13px 0 7px 0;
    page-break-after: avoid;
    text-transform: none;
  }}
  h2 {{
    font-size: 10.6pt;
    color: #1F2937;
    margin: 9px 0 4px 0;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 6.5px 0;
    text-align: justify;
  }}
  ul, ol {{
    margin: 3px 0 7px 0;
    padding-left: 18px;
  }}
  li {{
    margin-bottom: 3px;
    text-align: justify;
  }}

  /* LaTeX booktabs tarzi akademik tablolar */
  table.booktabs {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 11px 0;
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    font-size: 8.1pt;
    page-break-inside: avoid;
  }}
  table.booktabs caption {{
    caption-side: top;
    text-align: left;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 8.8pt;
    color: #1F2937;
    margin-bottom: 4px;
  }}
  table.booktabs thead th {{
    border-top: 1.4pt solid #111827;
    border-bottom: 0.7pt solid #111827;
    padding: 5.5px 4.5px;
    text-align: center;
    font-weight: 700;
    color: #111827;
    background: #F9FAFB;
  }}
  table.booktabs thead th.sol {{ text-align: left; }}
  table.booktabs tbody td {{
    padding: 4.8px 4.5px;
    text-align: center;
    border-bottom: 0.4pt solid #E5E7EB;
    color: #1F2937;
  }}
  table.booktabs tbody td.sol {{ text-align: left; }}
  table.booktabs tbody tr:last-child td {{
    border-bottom: 1.4pt solid #111827;
  }}

  /* Akademik not / bulgu kutusu */
  .not-kutu {{
    background: #FAFAFA;
    border-left: 2.5pt solid #1B365D;
    border-top: 0.5pt solid #D1D5DB;
    border-right: 0.5pt solid #D1D5DB;
    border-bottom: 0.5pt solid #D1D5DB;
    padding: 7px 11px;
    margin: 8px 0 10px 0;
    page-break-inside: avoid;
    font-size: 9.1pt;
  }}
  .not-kutu.vurgu {{
    border-left-color: #8B1E24;
    background: #FDF7F7;
  }}
  .not-baslik {{
    font-weight: 700;
    color: #1B365D;
    margin-bottom: 3px;
  }}
  .not-kutu.vurgu .not-baslik {{
    color: #8B1E24;
  }}

  /* Sekiller */
  .sekil {{
    margin: 8px 0 11px 0;
    page-break-inside: avoid;
    text-align: center;
  }}
  .sekil svg {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
  }}
  .sekil-alt {{
    font-size: 8.5pt;
    color: #374151;
    margin-top: 4px;
    font-style: italic;
  }}
</style>
</head>
<body>

<!-- ==================== KAPAK SAYFASI ==================== -->
<div class="kapak">
  <div class="kapak-kurum">
    <div class="kapak-uni">SAKARYA ÜNİVERSİTESİ</div>
    <div class="kapak-fak">Bilgisayar ve Bilişim Bilimleri Fakültesi — Bilgisayar Mühendisliği Bölümü</div>
    <div class="kapak-donem">2026 – 2027 Güz Yarıyılı • İşletim Sistemleri Dersi Projesi</div>
  </div>

  <div class="kapak-merkez">
    <div class="kapak-tur">Teknik Proje Raporu</div>
    <div class="kapak-baslik">Çoklu İş Parçacıklı Üretici–Tüketici, Grafik İndirgeme Tabanlı Kilitlenme Analizi ve Performans Değerlendirme Sistemi</div>
    <div class="kapak-cizgi"></div>
    <div class="kapak-ozet">
      <div class="kapak-ozet-baslik">Özet</div>
      Bu çalışmada, POSIX iş parçacıkları üzerinde çalışan genelleştirilmiş bir Üretici–Tüketici ve
      ara-işleyici veri hattı simülatörü tasarlanmış ve deneysel olarak incelenmiştir. Sistem; sonlu durumlu
      bir sözcük çözümleyici (mini lexer) ile yapılandırma ayrıştırması, monotonik çift imleçli dairesel
      tamponlar, izlenebilir karşılıklı dışlama kilitleri, Coffman–Elphick–Shoshani Grafik İndirgeme (Sink
      Peeling) ile Floyd Kaplumbağa-Tavşan algoritmasını birleştiren çift katmanlı bir kilitlenme gözcüsü ve
      Algorithm R rezervuar örneklemeli performans telemetrisi içermektedir. Şartnamedeki beş farklı iş yükü
      senaryosu 60'ar saniye koşturulmuş; yüksek yük altında 5,08 kat doğrusal ölçeklenme, yapay kilitlenme
      senaryosunda 2.409 gerçek döngüsel kilitlenmenin tam tespiti ve kurtarılması, darboğaz ile döngüsel
      bağımlılık senaryolarında ise sıfır yanlış pozitif başarımı elde edilmiştir.
    </div>
  </div>

  <div class="kapak-alt">
    <table class="kapak-bilgi">
      <thead>
        <tr><th style="width:45px; text-align:center;">No</th><th>Grup Üyesi — Ad Soyad</th></tr>
      </thead>
      <tbody>
        {uye_satirlari}
      </tbody>
    </table>
    <div class="kapak-alt-not">
      <span><strong>Kaynak Depo:</strong> github.com/semihalici/sau-os-pipeline-lab</span>
      <span><strong>Teslim Tarihi:</strong> Aralık 2026</span>
    </div>
  </div>
</div>

<!-- ==================== 1. GIRIS ==================== -->
<h1>1. Giriş</h1>

<p>
Modern işletim sistemleri ve yüksek eşzamanlılıklı sistem yazılımları; görev kuyruklama, çok aşamalı veri
akış hatları (data pipelines), iş zamanlama (scheduling) ve paylaşılan bellek kaynaklarının güvenli
yönetimi gibi kritik problemleri çoklu iş parçacıklı mimarilerle ele alır. Paylaşılan sınırlı tamponlara
aynı anda erişen iş parçacıklarının uygun senkronizasyon mekanizmalarıyla koordine edilmemesi; yarış
durumlarına (race condition), veri tutarsızlığına, kaynak açlığına (starvation) ve sistemin tamamen
ilerleyemez hale gelmesine yol açan kilitlenmelere (deadlock) sebep olmaktadır.
</p>

<p>
Bu projede, C11 ve POSIX iş parçacığı standardı temel alınarak yapılandırılabilir bir <strong>Üretici–Tüketici
ve Ara-İşleyici Veri Hattı Sistemi</strong> geliştirilmiştir. Uygulama temel eşzamanlı veri aktarımına ek olarak,
çalışma anında iş parçacıkları ile kaynaklar arasındaki bekleme ilişkilerini izleyen <strong>Çift Katmanlı
Kaynak Tahsis Grafiği (RAG) / Bekleme Grafiği (WFG) Gözcüsü</strong> ve bekleme dağılımı (ortalama, medyan
p50, p95), bloke süresi, kilit çekişmesi, tampon doluluğu ile süreç CPU kullanımını ölçen bir telemetri
katmanı barındırmaktadır.
</p>

<p>
Sistemin doğrulaması iki düzeyde yürütülmüştür: (i) ayrıştırıcı sözdizimi, 1.000 öğelik eşzamanlı tampon
bütünlüğü ve yapay grafik senaryolarını denetleyen 11 otomatik birim testi; (ii) düşük yük, yüksek yük,
yapay kilitlenme, darboğaz ve döngüsel bağımlılık senaryolarının her birinin tam 60 saniye gerçek zamanlı
çalıştırıldığı beş resmi deney (artı kurtarmasız kontrol koşusu).
</p>

<!-- ==================== 2. TASARIM YAKLASIMI ==================== -->
<h1>2. Tasarım Yaklaşımı</h1>

<p>
Yazılım mimarisi sabit iki tampon varsayımından uzaklaşarak <strong>genelleştirilmiş kanal-tabanlı
modüler bir yapı</strong> üzerine oturtulmuştur. Sistem sekiz bağımsız modüle ayrılmış ve modüller arası
bağımlılıklar çevrimsiz yönlü bir çizge (DAG) izleyecek biçimde düzenlenmiştir. Kilitlenme gözcüsü, tampon
iç yapısına doğrudan bağımlı olmak yerine geri çağırım (callback) arayüzüyle haberleşerek hem yalıtılmış
birim testine hem de iç kilitlenmesizlik garantisine olanak tanımaktadır.
</p>

<div class="sekil">
  {svg_mimari_diyagram()}
  <div class="sekil-alt">Şekil 1: Sistemin katmanlı modüler mimarisi, veri hattı bileşenleri ve bağımsız RAG/WFG gözcü akışı.</div>
</div>

<h2>2.1 Sonlu Durumlu Sözcük Çözümleyici (Mini Lexer) ve Ayrıştırıcı</h2>
<p>
Yapılandırma dosyaları tampon kapasitelerini, saniye cinsinden toplam çalışma süresini, üretici–tüketici–ara-işleyici
bağlantılarını ve milisaniye cinsinden zamanlamaları içerir. Kırılgan metin bölme yöntemleri yerine, satırları
karakter düzeyinde tarayarak belirteç (token) akışına dönüştüren bir <strong>sonlu durumlu sözcük çözümleyici</strong>
tasarlanmıştır. Çözümleyici satır içi veya tam satır açıklamaları temizler; kimlik, tamsayı, köşeli parantez,
yön oku ve iki nokta belirteçlerini üreterek üç ayrı geçişte dilbilgisi ve anlamsal doğrulama uygular. Bu
sayede satır sırasından ve iş parçacığı öneklerinden bağımsız olarak en az üç iş parçacığı kuralı, pozitif
tampon boyutları ve tanımsız tampon başvuruları satır numaralı Türkçe uyarılarla denetlenir.
</p>

<h2>2.2 Zamanlama Hassasiyeti ve Taşınabilirlik</h2>
<p>
Ödev şartnamesinde iş parçacığı bekleme davranışları kavramsal olarak uyuma işleviyle ifade edilmekle birlikte,
tüm yapılandırma ve deney aralıkları <strong>2 ms ile 100 ms arasında milisaniye hassasiyetindedir</strong>.
Tam saniye çözünürlüklü standart uyuma çağrısı bu deneyleri karşılayamayacağından, sistemde POSIX uyumlu
nanosaniye hassasiyetli kesilebilir uyuma mekanizması kullanılmıştır. Uzun uykular 20 ms'lik alt dilimlere
bölünerek durdurma bayrağına ve kesme sinyallerine (SIGINT) milisaniyeler içinde yanıt verilir. Tüm süre
ölçümleri saat kaymalarından etkilenmeyen <strong>monotonik saat</strong> üzerinden alınırken, koşul değişkeni
zaman aşımları Linux ve macOS arasında tam taşınabilirlik için standart gerçek zaman saatiyle hesaplanır.
</p>

<h2>2.3 Düşük Çekişmeli Olay Günlüğü ve Rezervuar Telemetrisi</h2>
<p>
Yüksek eşzamanlılıkta her olayı kilitleyerek terminale basmak giriş/çıkış darboğazı yaratacağından, olay
günlüğü metin biçimlendirmesini kilit dışında hazırlamakta ve dosya yazımında 64 KB tampon kullanmaktadır.
Performans telemetrisinde ise her iş parçacığı kendi sayaçlarını paylaşımsız yerel bellekte tutar; aykırı
gecikmeleri (p50 ve p95) sabit bellekte yansız biçimde hesaplamak için <em>Vitter'ın Algorithm R rezervuar
örneklemesi</em> (iş parçacığı başına 2.048 örnek) uygulanır.
</p>

<!-- ==================== 3. SENKRONIZASYON TASARIMI ==================== -->
<h1>3. Senkronizasyon Tasarımı</h1>

<p>
Paylaşılan sınırlı tamponlar, Linux çekirdeğindeki <em>kfifo</em> tasarımından esinlenen <strong>monotonik
çift imleçli dairesel kuyruk</strong> olarak gerçekleştirilmiştir. Klasik baş/son/sayaç üçlüsü yerine yalnızca
ileri yönde artan 64 bitlik bir <em>yazma imleci</em> ve bir <em>okuma imleci</em> tutulur; anlık doluluk her
zaman iki imleç arasındaki farktan hesaplandığı için indeks ve sayaç tutarsızlığı yapısal olarak ortadan
kaldırılır. Her öğe kaynak üreticinin kimliğini ve sıra numarasını kodlayarak loglarda uçtan uca izlenebilir.
</p>

<h2>3.1 İzlenebilir ve Kesilebilir Mantıksal Tampon Kilidi</h2>
<p>
İsimsiz POSIX semaforlarının işletim sistemleri arasındaki taşınabilirlik farklarından kaçınmak ve kilit
bekleme süresini, kaynak çekişmesini ile kurban geri çekilmesini tam kontrol edebilmek için her tampon,
kısa ömürlü bir iç karşılıklı dışlama kilidi (mutex) ve üç koşul değişkeni (<em>kilit serbest</em>,
<em>tampon boş değil</em>, <em>tampon dolu değil</em>) üzerine kurulu <strong>izlenebilir mantıksal kilit</strong>
yapısıyla korunmaktadır.
</p>

<div class="sekil">
  {svg_senkronizasyon_diyagram()}
  <div class="sekil-alt">Şekil 2: İzlenebilir tampon kilidi, dolu/boş koşul değişkenleri ve kurban kurtarma durum geçiş diyagramı.</div>
</div>

<h2>3.2 Karşılıklı Dışlama, Kilit Hiyerarşisi ve Doğruluk</h2>
<ul>
  <li><strong>Atomik Serbest Bırakma ve Sahte Uyanma Koruması:</strong> Tampon doluyken ekleme yapmak isteyen
  üretici veya boşken veri almak isteyen tüketici, mantıksal tampon kilidini atomik biçimde bırakıp ilgili
  koşul değişkeninde bekler. Tüm koşul beklemeleri döngü içinde denetlenerek sahte uyanmalara (spurious
  wakeup) karşı güvence sağlanır.</li>
  <li><strong>Tek Yönlü Kilit Hiyerarşisi:</strong> Tampon iç kilidi yalnızca tek yönde RAG grafik kilidine
  erişir; gözcü ise grafik kilidini tutarken hiçbir tampon veya log kilidine dokunmaz ve kurban uyandırma
  çağrısını grafik kilidini bıraktıktan sonra yürütür. Bu hiyerarşi, altyapının kendi içinde kilitlenmesini
  matematiksel olarak engeller.</li>
  <li><strong>Ayrık ve Zıt Kilit Protokolleri:</strong> Normal modda ara-işleyiciler (ör. B→C3→A) önce kaynak
  tampondan öğeyi çekip kilidi bırakır, hesaplama süresini kilit dışında geçirir ve ardından hedef tampona
  yazar (Tut-ve-Bekle koşulu kırılır). Deney 3'te ise kilitlenmeyi yapay olarak oluşturmak için ara-işleyiciler
  ilk tampon kilidini bırakmadan karşı tampon kilidini isteyen zıt sıralı (A→B karşısında B→A) moda alınır.</li>
</ul>

<div class="not-kutu">
  <div class="not-baslik">Senkronizasyon Doğruluk Kanıtı (Otomatik Stres Testi)</div>
  2 üretici ve 2 tüketicinin 4 kapasiteli dar bir tampon üzerinde 1.000 benzersiz tamsayı aktardığı otomatik
  stres testinde üretilen ve tüketilen sayıların toplamı birebir eşit çıkmış, ekleme/çıkarma sayıları tam
  1.000 değerine ulaşmış ve kapanışta tampon tamamen boş kalmıştır (sıfır veri kaybı, sıfır yarış durumu).
</div>

<!-- ==================== 4. KILITLENME TESPIT YONTEMI ==================== -->
<h1>4. Kilitlenme (Deadlock) Tespit Yöntemi</h1>

<p>
Coffman koşullarına göre gerçek bir kilitlenme ancak karşılıklı dışlama, tut-ve-bekle, kesintisizlik ve
döngüsel beklemenin eşzamanlı varlığında ortaya çıkar. Yalnızca sabit bir süre hareketsizlik arayan basit
zaman aşımı yöntemleri, gerçek kilitlenme ile yavaş üreticiden doğan uzun darboğaz beklemelerini ayırt edemez.
Bu projede kesin yapısal analiz sağlayan <strong>Çift Katmanlı RAG/WFG Gözcü Modülü</strong> geliştirilmiştir.
</p>

<div class="sekil">
  {svg_rag_wfg_diyagram()}
  <div class="sekil-alt">Şekil 3: RAG'dan WFG'ye indirgeme, Grafik İndirgeme (Sink Peeling) + Floyd ile saf döngü çıkarımı ve Katman 2 tampon döngüsü.</div>
</div>

<h2>4.1 Katman 1: Grafik İndirgeme (Sink Peeling) ve Floyd Döngü Çıkarımı</h2>
<p>
Her iş parçacığı kilit beklerken RAG üzerinde <em>istek kenarı</em> (T → R), kilidi aldığında <em>tahsis
kenarı</em> (R → T) oluşturur. Gözcü iş parçacığı her <strong>20 ms</strong>'de bir grafiğin tutarlı anlık
görüntüsünü alarak Bekleme Grafiğini (WFG) kurar: <em>u</em> iş parçacığı <em>r</em> kilidini beklerken
<em>r</em> kilidi <em>v</em> tarafından tutuluyorsa <em>u → v</em> kenarı eklenir.
</p>

<p>
Klasik özyinelemeli aramalar yerine işletim sistemi literatüründeki <strong>Coffman–Elphick–Shoshani
Grafik İndirgeme (Sink Peeling)</strong> yöntemi uygulanır: önce çıkış derecesi sıfır olan (hiçbir kaynağı
beklemeyen) iş parçacıkları kuyruğa alınıp elenir; bu düğümlere yönelen bekleme kenarları kaldırıldıkça
serbest kalan diğer düğümler de zincirleme soyulur. İndirgeme sonunda geriye düğüm kalmadıysa grafik kesin
olarak çevrimsizdir. İndirgenemeyen düğümler kaldığında ise bunların her birinin indirgenmemiş alt-grafikte
mutlaka bir ardılı bulunur; bu alt-grafik üzerinde <strong>Floyd Kaplumbağa-Tavşan yürüyüşü</strong>
çalıştırılarak dışarıdan döngüye bağlanan kuyruk iş parçacıkları (ör. P1) otomatik dışlanır ve yalnızca saf
döngü yolu — örneğin <em>C1 (11,5 ms) → [Kilit:B] → C3 (11,5 ms) → [Kilit:A] → C1</em> — tam olarak çıkarılır.
</p>

<h2>4.2 Katman 2: Tampon Döngüsü, Çift Sayım Önleme ve Dönen Kurban Kurtarması</h2>
<p>
Gözcünün ikinci katmanı, tam dolu tamponlarda aktif boşaltıcı tüketici kalmadığı durumları kanal bağımlılık
grafiğine aktarır ve aynı Grafik İndirgeme + Floyd motoruyla <strong>tampon düzeyi döngüsel kilitlenmeleri</strong>
yakalar. Buna karşılık üreticisi çalışan ama yavaş olan boş tampon beklemeleri (Deney 4 ve 5) kilitlenme
olarak değil, 500 ms eşiğinin üzerinde <strong>uzun bloke / darboğaz uyarısı</strong> olarak ayrıştırılır.
</p>

<p>
Aynı donmuş döngünün her 20 ms'de bir yeniden sayılmasını önlemek için çıkarılan her döngü en küçük düğüm
kimliğinden başlayacak şekilde kanonikleştirilip <strong>FNV-1a özet imzası</strong> ile tekilleştirilir.
60 saniyelik kilitlenme sıklığı deneyinde sistemin ilk anda tamamen durmaması için varsayılan olarak
<strong>dönen kurban seçimi</strong> uygulanır: gözcü her yeni döngüde sıradaki katılımcıyı kurban seçer,
kurban elindeki ilk kilidi bırakarak 2–7 ms rastgele geri çekilme sonrası yeniden dener; böylece açlık önlenir.
</p>

<!-- ==================== 5. DENEYLER ==================== -->
<h1>5. Deneyler</h1>

<p>
Ödev şartnamesindeki <strong>beş resmi deney</strong>, her biri tam <strong>60 saniye</strong> (t:60)
sürecek biçimde sırayla ve yalıtılmış olarak koşturulmuştur. Ayrıca kurtarma mekanizmasının etkisini nicel
olarak karşılaştırmak için Deney 3 topolojisi kurtarma kapalı halde 10 saniyelik bir kontrol koşusuyla
(<em>Deney 3b</em>) incelenmiştir.
</p>

<table class="booktabs">
  <caption><strong>Tablo 1:</strong> Resmi 60 saniyelik deney senaryolarının yapılandırma parametreleri ve test hedefleri.</caption>
  <thead>
    <tr>
      <th class="sol" style="width:17%;">Deney</th>
      <th style="width:16%;">Üreticiler</th>
      <th style="width:23%;">Tüketiciler / Topoloji</th>
      <th style="width:11%;">Tampon</th>
      <th class="sol" style="width:33%;">İncelenen Davranış</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="sol"><strong>Deney 1: Düşük Yük</strong></td>
      <td>2 × 10 ms</td>
      <td>2 × 10 ms (A→C)</td>
      <td>A[6]</td>
      <td class="sol">Dengeli temel senaryo; düşük çekişme ve ideal doluluk.</td>
    </tr>
    <tr>
      <td class="sol"><strong>Deney 2: Yüksek Yük</strong></td>
      <td>10 × 10 ms</td>
      <td>10 × 10 ms (A→C)</td>
      <td>A[20]</td>
      <td class="sol">5 kat yüksek iş parçacığında ölçeklenme ve kilit rekabeti.</td>
    </tr>
    <tr>
      <td class="sol"><strong>Deney 3: Kilitlenme</strong></td>
      <td>4 × 10 ms (2→A, 2→B)</td>
      <td>5 × 10 ms (2 A→C→B, 2 B→C→A, 1 A→C)</td>
      <td>A[5], B[5]</td>
      <td class="sol">Zıt kilit sırası (A→B vs B→A) ile yapay AB-BA kilitlenme.</td>
    </tr>
    <tr>
      <td class="sol"><strong>Deney 4: Darboğaz</strong></td>
      <td>4 × 50 ms</td>
      <td>10 × 10 ms (A→C)</td>
      <td>A[5]</td>
      <td class="sol">Yavaş üretici / hızlı tüketici dengesizliği ve sıfır yanlış pozitif.</td>
    </tr>
    <tr>
      <td class="sol"><strong>Deney 5: Döngüsel Bağ.</strong></td>
      <td>2 × 100 ms (P→A)</td>
      <td>10 × 10 ms (2 A→B, 6 B→A, 2 A→C)</td>
      <td>A[5], B[5]</td>
      <td class="sol">A↔B geri beslemesinde akış korunumu ve B tüketicisi bloklanması.</td>
    </tr>
  </tbody>
</table>

<h2>5.1 Ölçüm Bulguları ve Deney Bazlı Gözlemler</h2>

<table class="booktabs">
  <caption><strong>Tablo 2:</strong> Beş resmi 60 saniyelik deneyden elde edilen gerçek telemetri ölçümleri (CSV çıktısı).</caption>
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

<ul>
  <li><strong>Deney 1 (Düşük Yük):</strong> P1 ve P2 her biri 4.962 öğe üretmiş, C1 (4.962) ve C2 (4.959)
  %0,10 bloklanma ve 0,028 ms ortalama kilit beklemesiyle tüketmiştir; A[6] %46,3 ortalama dolulukta dengelenmiştir.</li>
  <li><strong>Deney 2 (Yüksek Yük):</strong> 20 iş parçacığı <strong>50.354 üretim / 50.340 tüketim</strong>
  gerçekleştirmiş, tüm üreticiler 5.025–5.044 bandında eşit pay almıştır. Kilit çekişmesi %3,47'ye çıksa da
  A[20] tamponu ortalama beklemeyi 0,132 ms'de tutmuştur.</li>
  <li><strong>Deney 3 (Kurtarma Açık) ve Deney 3b (Kurtarma Kapalı):</strong> İlk AB-BA kilitlenmesi 0,024. sn'de
  yakalanmış; 60 sn boyunca <strong>2.409 kilitlenme (40,10/sn)</strong> tespit edilip tamamı geri çekilmeyle
  çözülmüştür (%92,99 çekişme, %85,44 bloke, 13,77 öğe/sn verim). Kurtarmanın kapatıldığı 10 sn'lik Deney 3b
  koşusunda ise 0,030. sn'deki ilk kilitlenme tüm 9 iş parçacığını kilitlemiş (%99,85 bloke, 0 tüketim), gözcü
  aynı döngüyü tekil olarak 1 kez saymış ve 10. sn'de program asılmadan kapanmıştır.</li>
  <li><strong>Deney 4 (Darboğaz):</strong> 4 yavaş üretici 3.607 öğe üretmiş, 10 hızlı tüketici tamamını anında
  tüketerek A[5]'i %0,67 dolulukta bırakmıştır. Tüketiciler ortalama ~55,1 sn boş tampon beklerken gözcü 61
  darboğaz uyarısı üretmiş ve <strong>0 yanlış pozitif kilitlenme</strong> kaydetmiştir.</li>
  <li><strong>Deney 5 (Döngüsel Bağımlılık):</strong> Harici üreticiler (P1, P2) 905 öğe üretirken çıkış
  tüketicileri (C9, C10) 904 öğe tüketmiştir (%99,9 kütle korunumu). C1–C2'nin B'ye gönderdiği 915 öğenin
  tamamı C3–C8 tarafından A'ya döndürülmüş, 6 adet B→A iş parçacığı seyrek B akışı yüzünden ~57,9 sn bloke
  kalmasına karşın ayrık kilit protokolüyle hiç kilitlenme oluşmamıştır.</li>
</ul>

<!-- ==================== 6. PERFORMANS DEGERLENDIRMESI ==================== -->
<h1>6. Performans Değerlendirmesi</h1>

<p>
Toplanan ölçümler; eşzamanlı ölçeklenebilirlik, kilitlenmenin verim maliyeti, kurban kurtarma adaleti ve
kilit beklemesi ile tampon darboğazı ayrımı başlıklarında değerlendirilmiştir.
</p>

<div class="sekil">
  {svg_verim_ve_cekisme(veriler)}
  <div class="sekil-alt">Şekil 4: Beş deneyin (a) saniye başına üretim verimi ve (b) kilit çekişme oranı ile ortalama tampon doluluğu.</div>
</div>

<h2>6.1 Ölçeklenebilirlik ve Kilit Çekişmesi (Deney 1 vs. Deney 2)</h2>
<p>
İş parçacığı sayısı 5 kat (4 → 20), tampon boyutu 3,33 kat (6 → 20) artırıldığında sistem verimi 165,18'den
838,68 öğe/sn'ye çıkarak <strong>{tr_sayi(olcek, 2)} kat doğrusal ölçeklenme</strong> göstermiştir. Monotonik
imleç güncellemelerinin kritik bölgede yalnızca nanosaniyeler sürmesi ve 10 ms'lik hesaplama beklemelerinin
kilit dışında icra edilmesi sayesinde Amdahl Yasası'ndaki seri kesir ihmal edilebilir düzeyde kalmış; 20 iş
parçacığı altında bile çekişme %3,47 ve süreç CPU kullanımı %2,60 ile sınırlanmıştır.
</p>

<div class="sekil">
  {svg_bekleme_ve_bloke(veriler)}
  <div class="sekil-alt">Şekil 5: Beş deneyin (a) ortalama ve p95 bekleme süreleri (ms) ile (b) toplam bloke oranı (%) ve CPU kullanımı.</div>
</div>

<h2>6.2 Kilitlenme Maliyeti ve Kurtarma Adaleti (Deney 3 vs. Deney 3b)</h2>
<p>
Zıt kilit sırasının yol açtığı saniyede 40,10 kilitlenme ve %92,99 çekişme, 4 üreticinin teorik 330+ öğe/sn
kapasitesini <strong>13,77 öğe/sn</strong>'ye (%96 üzeri kayıp) düşürmüş ve tamponları %98,62 dolulukta
kilitlemiştir. Buna karşın dönen kurban kurtarması sistemi kurtarmasız moddaki tam durmadan (0 tüketim)
çıkararak kesintisiz ilerletmiştir. Şekil 6(a)'da görüldüğü gibi 2.409 geri çekilme, dört ara-işleyici arasında
<strong>C1: 614, C2: 596, C3: 625, C4: 574</strong> şeklinde ideal ortalama olan 602,3 etrafında ±%4,6 dar
sapmayla adil biçimde paylaşılmıştır.
</p>

<div class="sekil">
  {svg_deney5_akis_ve_deney3_kurban()}
  <div class="sekil-alt">Şekil 6: (a) Deney 3'te dönen kurban seçiminin adil dağılımı ve (b) Deney 5 döngüsel akış korunumu.</div>
</div>

<h2>6.3 Kilit Beklemesi ile Tampon Darboğazının Ayrıştırılması (Deney 4 ve Deney 5)</h2>
<p>
Deney 4 (131,17 ms) ve Deney 5 (197,27 ms) ortalama bekleme süreleri bakımından Deney 3'ü (43,15 ms) aşsa da,
telemetrinin iki bekleme türünü ayırması kritik farkı gösterir: Deney 3'te kilit beklemesi <strong>33,20 ms</strong>
iken, Deney 4–5'te yalnızca <strong>0,027–0,028 ms</strong> düzeyindedir (yaklaşık 1.200 kat düşük). Deney 4–5'teki
gecikmenin neredeyse tamamı boş tampon beklemekten (%0,67 ve %0,36 doluluk) doğmaktadır. Deney 5'te A↔B
döngüsündeki her öğenin %50 olasılıkla B'ye yönlenmesi, A üzerindeki trafiği teorik geometrik seri toplamı
olan 2,00× değerine neredeyse birebir uyarak <strong>2,011× (1.820 öğe)</strong> seviyesine taşımıştır.
</p>

<div class="not-kutu vurgu">
  <div class="not-baslik">Kritik Bulgulama: Grafik İndirgeme ile Salt Zaman Aşımının Farkı</div>
  Deney 5'te tekil tüketici beklemesi 2.600 ms'ye ulaşmıştır. Sabit bir zaman aşımı kuralı kullanıldığında Deney 4
  ve Deney 5 çok sayıda yanlış kilitlenme alarmı üretecekken, Grafik İndirgeme + Floyd gözcüsü her iki deneyde de
  döngü olmadığını kanıtlayarak <strong>0 yanlış pozitif</strong> ile %100 sınıflandırma doğruluğu elde etmiştir.
</div>

<!-- ==================== 7. SONUC ==================== -->
<h1>7. Sonuç</h1>

<p>
Bu projede çoklu iş parçacıklı Üretici–Tüketici ve zincirleme veri hattı problemi, C11 ve POSIX standartlarında
özgün ve taşınabilir bir mimariyle gerçekleştirilmiştir. Sonlu durumlu sözcük çözümleyici, monotonik çift imleçli
dairesel tamponlar, izlenebilir mantıksal kilitler ve Grafik İndirgeme + Floyd tabanlı çift katmanlı kilitlenme
gözcüsü 11 otomatik birim testi ve beş adet 60 saniyelik gerçek deneyle doğrulanmıştır.
</p>

<ol>
  <li><strong>Ölçeklenebilir Senkronizasyon:</strong> Kısa kritik bölgeler ve ayrık kilit protokolü ile 20 iş
  parçacığında 50.354 öğe sıfır veri kaybı, %3,47 çekişme ve 5,08 kat doğrusal verim artışı sağlanmıştır.</li>
  <li><strong>Kesin Kilitlenme Analizi:</strong> Deney 3'te 2.409 gerçek AB-BA kilitlenmesi tam döngü yoluyla
  yakalanıp açlık olmadan kurtarılırken, darboğaz senaryolarında (Deney 4–5) 0 yanlış pozitif üretilmiştir.</li>
  <li><strong>Nicel Performans Görünürlüğü:</strong> Kilit ve tampon beklemelerinin p50/p95 dağılımıyla birlikte
  ayrı ölçülmesi, darboğaz kök nedenlerinin tahmin yerine doğrudan veriye dayalı açıklanmasını sağlamıştır.</li>
</ol>

<p>
İleriye dönük olarak sistem; çok süreçli yapılar için paylaşılan bellek destekli RAG, çalışma anında kilit
sıralamasını zorlayan önleyici Bankacı/sıralama modu ve dengesiz iş yüklerinde boşta bekleyen tüketicileri
uyarlayan dinamik iş parçacığı havuzu ile genişletilebilir.
</p>

<h2>Kaynakça</h2>
<ul>
  <li>Coffman, E. G., Elphick, M., &amp; Shoshani, A. (1971). System Deadlocks. <em>ACM Computing Surveys</em>, 3(2), 67–78.</li>
  <li>Silberschatz, A., Galvin, P. B., &amp; Gagne, G. (2018). <em>Operating System Concepts</em> (10th ed.). Wiley.</li>
  <li>Tanenbaum, A. S., &amp; Bos, H. (2023). <em>Modern Operating Systems</em> (5th ed.). Pearson.</li>
  <li>IEEE &amp; The Open Group (2018). <em>POSIX.1-2017 (IEEE Std 1003.1)</em> — Threads, Condition Variables ve Monotonic Clock.</li>
  <li>Vitter, J. S. (1985). Random Sampling with a Reservoir. <em>ACM Trans. Math. Softw.</em>, 11(1), 37–57.</li>
</ul>

</body>
</html>
"""


def pdf_sayfa_sayisi(pdf_yolu):
    veri = Path(pdf_yolu).read_bytes()
    return len(re.findall(rb"/Type\s*/Page\b", veri))


def main():
    parser = argparse.ArgumentParser(description="Klasik Akademik Teknik Rapor PDF ureticisi")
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
