"""
==========================================================================
 PROGRAM ALGORITMA GENETIKA (GA) - KAMUS BAHASA DAERAH (BUGIS)
==========================================================================
Dataset  : data_set_bahasa_daerah.xlsx (Bahasa Bugis - Bahasa Indonesia)
Metode   : Genetic Algorithm untuk mencocokkan/menemukan sebuah kata
           target dari kamus, dengan tahapan yang bisa dijalankan
           step-by-step lewat menu (Populasi, Fitness, Seleksi Roulette,
           Cross Over, Mutasi, Generasi Baru) ATAU otomatis penuh.
==========================================================================
"""

import random
import string

# ============================================================
# 1. DATABASE KAMUS SEDERHANA (10 data kata)
#    Bahasa Bugis - Bahasa Indonesia
# ============================================================
KAMUS = [
    ("Bola",   "Rumah"),
    ("Ana",    "Anak"),
    ("Indo",   "Ibu"),
    ("Ambo",   "Ayah"),
    ("Wae",    "Air"),
    ("Bosi",   "Hujan"),
    ("Manu",   "Ayam"),
    ("Tedong", "Kerbau"),
    ("Lopi",   "Perahu"),
    ("Bale",   "Ikan"),
]

GENE_POOL = string.ascii_lowercase  # ruang gen (a-z)

# Parameter GA (bisa diubah)
UKURAN_POPULASI = 20
LAJU_MUTASI = 0.05
MAKSIMAL_GENERASI = 500


# ============================================================
# 2. STATE PROGRAM (menyimpan kondisi GA antar-menu)
# ============================================================
class StateGA:
    def __init__(self):
        self.target = None          # kata target (huruf kecil, tanpa spasi)
        self.target_asli = None     # kata target tampilan asli
        self.arti = None
        self.populasi = []
        self.fitness_list = []
        self.hasil_seleksi = []
        self.hasil_crossover = []
        self.hasil_mutasi = []
        self.generasi = 0


state = StateGA()


# ============================================================
# 3. FUNGSI-FUNGSI KAMUS
# ============================================================
def tampilkan_kamus():
    print("\n=== ISI KAMUS BAHASA DAERAH (BUGIS) ===")
    print(f"{'No':<4}{'Bahasa Bugis':<15}{'Bahasa Indonesia':<20}")
    print("-" * 40)
    for i, (bugis, indo) in enumerate(KAMUS, start=1):
        print(f"{i:<4}{bugis:<15}{indo:<20}")
    print(f"\nTotal kata dalam kamus: {len(KAMUS)}")


def cari_kata():
    kunci = input("Masukkan kata yang dicari (Bugis/Indonesia): ").strip().lower()
    ditemukan = None
    for bugis, indo in KAMUS:
        if kunci == bugis.lower() or kunci == indo.lower():
            ditemukan = (bugis, indo)
            break

    if ditemukan:
        bugis, indo = ditemukan
        print(f"\nDitemukan! '{bugis}' (Bugis) = '{indo}' (Indonesia)")
        pakai = input("Jadikan kata ini sebagai target Algoritma Genetika? (y/n): ").strip().lower()
        if pakai == "y":
            set_target(bugis, indo)
            print(f"Target GA sekarang: '{state.target_asli}'")
    else:
        print("\nKata tidak ditemukan dalam kamus.")


def set_target(bugis, indo):
    state.target = bugis.lower()
    state.target_asli = bugis
    state.arti = indo
    # Reset seluruh siklus GA karena target berubah
    state.populasi = []
    state.fitness_list = []
    state.hasil_seleksi = []
    state.hasil_crossover = []
    state.hasil_mutasi = []
    state.generasi = 0


def pastikan_target():
    """Pastikan target sudah dipilih sebelum proses GA dijalankan."""
    if state.target is None:
        print("\nBelum ada kata target. Silakan pilih lewat menu '2. Cari Kata' terlebih dahulu,")
        print("atau pilih kata langsung dari kamus di bawah ini:")
        tampilkan_kamus()
        pilihan = input("Masukkan nomor kata dari kamus di atas: ").strip()
        if pilihan.isdigit() and 1 <= int(pilihan) <= len(KAMUS):
            bugis, indo = KAMUS[int(pilihan) - 1]
            set_target(bugis, indo)
            print(f"Target GA sekarang: '{state.target_asli}'")
            return True
        else:
            print("Pilihan tidak valid.")
            return False
    return True


# ============================================================
# 4. FUNGSI-FUNGSI ALGORITMA GENETIKA
# ============================================================
def buat_individu(panjang):
    return "".join(random.choice(GENE_POOL) for _ in range(panjang))


def hitung_fitness(individu, target):
    """Jumlah karakter yang cocok posisi & huruf dengan target."""
    return sum(1 for a, b in zip(individu, target) if a == b)


def tampilkan_populasi():
    if not pastikan_target():
        return
    if not state.populasi:
        state.populasi = [buat_individu(len(state.target)) for _ in range(UKURAN_POPULASI)]
        print(f"\nPopulasi awal ({UKURAN_POPULASI} individu) berhasil dibuat secara acak.")
    else:
        print(f"\nPopulasi generasi ke-{state.generasi} (jumlah: {len(state.populasi)}):")

    print(f"Target kata : '{state.target}'  (panjang {len(state.target)})")
    for i, ind in enumerate(state.populasi, start=1):
        print(f"  {i:2d}. {ind}")


def hasil_fitness():
    if not pastikan_target():
        return
    if not state.populasi:
        print("\nPopulasi belum ada. Membuat populasi awal dulu...")
        tampilkan_populasi()

    state.fitness_list = [hitung_fitness(ind, state.target) for ind in state.populasi]
    panjang = len(state.target)

    print(f"\n=== HASIL FITNESS (target: '{state.target}') ===")
    print(f"{'No':<4}{'Individu':<15}{'Fitness':<10}{'Fitness (%)':<12}")
    print("-" * 40)
    for i, (ind, fit) in enumerate(zip(state.populasi, state.fitness_list), start=1):
        persen = fit / panjang * 100
        print(f"{i:<4}{ind:<15}{fit:<10}{persen:<10.1f}%")

    terbaik_idx = state.fitness_list.index(max(state.fitness_list))
    print(f"\nIndividu terbaik: '{state.populasi[terbaik_idx]}' "
          f"dengan fitness {state.fitness_list[terbaik_idx]}/{panjang}")

    if state.populasi[terbaik_idx] == state.target:
        print(">>> Kata target SUDAH DITEMUKAN pada populasi ini! <<<")


def seleksi_roulette():
    """Seleksi orang tua dengan metode Roulette Wheel (proporsional fitness)."""
    if not pastikan_target():
        return
    if not state.fitness_list:
        print("\nFitness belum dihitung. Menghitung fitness dulu...")
        hasil_fitness()

    # +1 agar individu berfitness 0 tetap punya peluang terpilih
    bobot = [f + 1 for f in state.fitness_list]
    total_bobot = sum(bobot)
    probabilitas = [b / total_bobot for b in bobot]

    jumlah_ortu = len(state.populasi)
    state.hasil_seleksi = random.choices(
        population=state.populasi, weights=probabilitas, k=jumlah_ortu
    )

    print(f"\n=== SELEKSI ROULETTE WHEEL ===")
    print(f"{'No':<4}{'Individu':<15}{'Fitness':<10}{'Peluang Terpilih (%)':<20}")
    print("-" * 50)
    for i, (ind, fit, p) in enumerate(zip(state.populasi, state.fitness_list, probabilitas), start=1):
        print(f"{i:<4}{ind:<15}{fit:<10}{p * 100:<18.2f}%")

    print(f"\nHasil {jumlah_ortu} induk terpilih (calon orang tua generasi berikutnya):")
    for i, ind in enumerate(state.hasil_seleksi, start=1):
        print(f"  {i:2d}. {ind}")


def cross_over():
    """Single-point crossover berpasangan dari hasil seleksi roulette."""
    if not pastikan_target():
        return
    if not state.hasil_seleksi:
        print("\nBelum ada hasil seleksi. Menjalankan Seleksi Roulette dulu...")
        seleksi_roulette()

    induk = state.hasil_seleksi[:]
    random.shuffle(induk)
    anak_anak = []

    print("\n=== PROSES CROSS OVER (Single-Point) ===")
    for i in range(0, len(induk) - 1, 2):
        induk1, induk2 = induk[i], induk[i + 1]
        if len(induk1) > 1:
            titik = random.randint(1, len(induk1) - 1)
        else:
            titik = 1
        anak1 = induk1[:titik] + induk2[titik:]
        anak2 = induk2[:titik] + induk1[titik:]
        anak_anak.extend([anak1, anak2])
        print(f"  Induk A: {induk1}  |  Induk B: {induk2}  |  Titik potong: {titik}")
        print(f"    -> Anak 1: {anak1}")
        print(f"    -> Anak 2: {anak2}")

    if len(induk) % 2 == 1:
        anak_anak.append(induk[-1])  # individu ganjil ikut tanpa dikawinkan

    state.hasil_crossover = anak_anak
    print(f"\nTotal keturunan hasil cross over: {len(state.hasil_crossover)}")


def mutasi():
    """Mutasi gen acak pada hasil cross over."""
    if not pastikan_target():
        return
    if not state.hasil_crossover:
        print("\nBelum ada hasil cross over. Menjalankan Cross Over dulu...")
        cross_over()

    hasil = []
    print(f"\n=== PROSES MUTASI (laju mutasi = {LAJU_MUTASI * 100:.0f}%) ===")
    for ind in state.hasil_crossover:
        ind_list = list(ind)
        termutasi = False
        for i in range(len(ind_list)):
            if random.random() < LAJU_MUTASI:
                lama = ind_list[i]
                ind_list[i] = random.choice(GENE_POOL)
                termutasi = True
                print(f"  '{ind}' -> posisi {i}: '{lama}' menjadi '{ind_list[i]}'")
        hasil_akhir = "".join(ind_list)
        hasil.append(hasil_akhir)
        if not termutasi:
            print(f"  '{ind}' -> tidak ada mutasi")

    state.hasil_mutasi = hasil
    print("\nHasil akhir setelah mutasi:")
    for i, ind in enumerate(state.hasil_mutasi, start=1):
        print(f"  {i:2d}. {ind}")


def generasi_baru():
    """Membentuk populasi generasi baru (dengan elitisme individu terbaik)."""
    if not pastikan_target():
        return
    if not state.hasil_mutasi:
        print("\nBelum ada hasil mutasi. Menjalankan Mutasi dulu...")
        mutasi()

    # Elitisme: individu terbaik dari generasi sekarang tetap dipertahankan
    if state.fitness_list:
        idx_terbaik = state.fitness_list.index(max(state.fitness_list))
        individu_terbaik = state.populasi[idx_terbaik]
        populasi_baru = [individu_terbaik] + state.hasil_mutasi[:UKURAN_POPULASI - 1]
    else:
        populasi_baru = state.hasil_mutasi[:UKURAN_POPULASI]

    state.populasi = populasi_baru
    state.generasi += 1
    # Reset tahapan sementara agar siklus menu dimulai lagi dari fitness
    state.fitness_list = []
    state.hasil_seleksi = []
    state.hasil_crossover = []
    state.hasil_mutasi = []

    print(f"\n=== GENERASI BARU TERBENTUK (Generasi ke-{state.generasi}) ===")
    for i, ind in enumerate(state.populasi, start=1):
        print(f"  {i:2d}. {ind}")

    terbaik = max(state.populasi, key=lambda ind: hitung_fitness(ind, state.target))
    print(f"\nIndividu terbaik generasi ini: '{terbaik}' "
          f"(fitness {hitung_fitness(terbaik, state.target)}/{len(state.target)})")
    if terbaik == state.target:
        print(">>> SELAMAT! Kata target berhasil ditemukan! <<<")


def jalankan_algoritma_genetika():
    """Menjalankan seluruh siklus GA otomatis dari awal sampai konvergen."""
    if not pastikan_target():
        return

    panjang = len(state.target)
    populasi = [buat_individu(panjang) for _ in range(UKURAN_POPULASI)]

    print(f"\n=== MENJALANKAN ALGORITMA GENETIKA OTOMATIS ===")
    print(f"Target : '{state.target}'  (arti: {state.arti})")
    print(f"Populasi: {UKURAN_POPULASI} | Laju mutasi: {LAJU_MUTASI} | Maks generasi: {MAKSIMAL_GENERASI}\n")

    for gen in range(1, MAKSIMAL_GENERASI + 1):
        fitness_list = [hitung_fitness(ind, state.target) for ind in populasi]
        terbaik_idx = fitness_list.index(max(fitness_list))
        terbaik = populasi[terbaik_idx]

        if gen % 10 == 0 or terbaik == state.target:
            print(f"  Generasi {gen:4d} | Terbaik: '{terbaik}' | Fitness: {fitness_list[terbaik_idx]}/{panjang}")

        if terbaik == state.target:
            print(f"\n>>> Kata '{state.target_asli}' (arti: {state.arti}) DITEMUKAN pada generasi ke-{gen}! <<<")
            state.populasi = populasi
            state.fitness_list = fitness_list
            state.generasi = gen
            return

        bobot = [f + 1 for f in fitness_list]
        induk_terpilih = random.choices(populasi, weights=bobot, k=UKURAN_POPULASI)
        random.shuffle(induk_terpilih)

        anak_anak = [terbaik]  # elitisme
        while len(anak_anak) < UKURAN_POPULASI:
            i1, i2 = random.sample(induk_terpilih, 2)
            titik = random.randint(1, panjang - 1) if panjang > 1 else 1
            anak = i1[:titik] + i2[titik:]
            anak = "".join(
                random.choice(GENE_POOL) if random.random() < LAJU_MUTASI else c
                for c in anak
            )
            anak_anak.append(anak)

        populasi = anak_anak

    print(f"\nBatas {MAKSIMAL_GENERASI} generasi tercapai tanpa konvergen sempurna.")
    state.populasi = populasi
    state.generasi = MAKSIMAL_GENERASI


# ============================================================
# 5. MENU UTAMA
# ============================================================
def tampilkan_menu():
    print("\n=== Kamus Bahasa Daerah ===")
    print("1. Tampilkan Kamus")
    print("2. Cari Kata")
    print("3. Jalankan Algoritma Genetika")
    print("4. Tampilkan Populasi")
    print("5. Hasil Fitness")
    print("6. Seleksi Roulette")
    print("7. Cross Over")
    print("8. Mutasi")
    print("9. Generasi Baru")
    print("10. Keluar")


def main():
    print("=" * 60)
    print(" PROGRAM ALGORITMA GENETIKA - KAMUS BAHASA DAERAH (BUGIS)")
    print("=" * 60)

    while True:
        tampilkan_menu()
        pilihan = input("\nPilih menu (1-10): ").strip()

        if pilihan == "1":
            tampilkan_kamus()
        elif pilihan == "2":
            cari_kata()
        elif pilihan == "3":
            jalankan_algoritma_genetika()
        elif pilihan == "4":
            tampilkan_populasi()
        elif pilihan == "5":
            hasil_fitness()
        elif pilihan == "6":
            seleksi_roulette()
        elif pilihan == "7":
            cross_over()
        elif pilihan == "8":
            mutasi()
        elif pilihan == "9":
            generasi_baru()
        elif pilihan == "10":
            print("\nTerima kasih telah menggunakan program ini. Sampai jumpa!")
            break
        else:
            print("\nPilihan tidak valid. Silakan masukkan angka 1-10.")


if __name__ == "__main__":
    main()
