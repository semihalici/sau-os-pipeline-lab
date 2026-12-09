# Sakarya Üniversitesi — İşletim Sistemleri Dersi Projesi
# Taşınabilir POSIX C11 Makefile (Linux ve macOS uyumlu)

CC      ?= gcc
CFLAGS  := -std=c11 -Wall -Wextra -Werror -O2 -pthread -Isrc
LDFLAGS := -pthread

BIN_DIR := bin
OBJ_DIR := build

ORTAK_KAYNAKLAR := \
	src/common/utils.c \
	src/izleyici_log.c \
	src/parser.c \
	src/metrik.c \
	src/gozcu_rag.c \
	src/ring_kanal.c \
	src/producer.c \
	src/consumer.c

ANA_KAYNAK   := src/main.c
TEST_KAYNAK  := tests/birim_test.c

ORTAK_NESNELER := $(patsubst %.c,$(OBJ_DIR)/%.o,$(ORTAK_KAYNAKLAR))
ANA_NESNE      := $(OBJ_DIR)/src/main.o
TEST_NESNE     := $(OBJ_DIR)/tests/birim_test.o

HEDEF      := $(BIN_DIR)/pipeline_lab
TEST_HEDEF := $(BIN_DIR)/birim_test

.PHONY: all test ornek deneyler clean

all: $(HEDEF)

$(HEDEF): $(ORTAK_NESNELER) $(ANA_NESNE)
	@mkdir -p $(BIN_DIR)
	$(CC) $(CFLAGS) -o $@ $^ $(LDFLAGS)

$(TEST_HEDEF): $(ORTAK_NESNELER) $(TEST_NESNE)
	@mkdir -p $(BIN_DIR)
	$(CC) $(CFLAGS) -o $@ $^ $(LDFLAGS)

$(OBJ_DIR)/%.o: %.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -c $< -o $@

test: $(TEST_HEDEF)
	./$(TEST_HEDEF)

ornek: $(HEDEF)
	./$(HEDEF) configs/ornek.cfg -t 3 -v --etiket="PDF Ornek Yapilandirma"

deneyler: $(HEDEF)
	@mkdir -p outputs
	@rm -f outputs/deney_sonuclari.csv
	./$(HEDEF) configs/deney1_dusuk_yuk.cfg   -c outputs/deney_sonuclari.csv -e "Deney 1: Dusuk Yuk"
	./$(HEDEF) configs/deney2_yuksek_yuk.cfg  -c outputs/deney_sonuclari.csv -e "Deney 2: Yuksek Yuk"
	./$(HEDEF) configs/deney3_kilitlenme.cfg  -c outputs/deney_sonuclari.csv -e "Deney 3: Kilitlenme"
	./$(HEDEF) configs/deney4_darbogaz.cfg    -c outputs/deney_sonuclari.csv -e "Deney 4: Darbogaz"
	./$(HEDEF) configs/deney5_dongusel.cfg    -c outputs/deney_sonuclari.csv -e "Deney 5: Dongusel Bagimlilik"

clean:
	rm -rf $(OBJ_DIR) $(BIN_DIR)
