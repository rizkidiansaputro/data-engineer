-- Master kecamatan dari master/kecamatan.csv (dimuat ulang setiap run).
CREATE TABLE kecamatan (
    kode_provinsi  text NOT NULL,
    kode_kabupaten text NOT NULL,
    kode_kecamatan text NOT NULL,
    nama_kecamatan text NOT NULL,
    PRIMARY KEY (kode_provinsi, kode_kabupaten, kode_kecamatan)
);

-- Pembayaran dari ekspor e-Bayar.
CREATE TABLE stg_ebayar (
    ntpd          text   NOT NULL,
    kode_bayar    text   NOT NULL,
    nop           text   NOT NULL,
    tahun_pajak   integer NOT NULL,
    kode_insentif text,
    pokok         bigint NOT NULL,
    potongan      bigint NOT NULL,
    denda         bigint NOT NULL,
    total_bayar   bigint NOT NULL,
    dibayar_pada  timestamptz NOT NULL,
    tanggal_wib   date   NOT NULL,
    kanal         text   NOT NULL
);

-- Output: penerimaan per tanggal WIB per kecamatan (kontrak, requirements §4).
CREATE TABLE penerimaan_harian (
    tanggal_wib      date    NOT NULL,
    kode_kecamatan   text    NOT NULL,
    nama_kecamatan   text,
    jumlah_transaksi integer NOT NULL,
    pokok            bigint  NOT NULL,
    potongan         bigint  NOT NULL,
    denda            bigint  NOT NULL,
    total_bayar      bigint  NOT NULL,
    PRIMARY KEY (tanggal_wib, kode_kecamatan)
);

-- Migration 001: Skema Awal e-Bayar Pipeline 
CREATE TABLE IF NOT EXISTS master_kecamatan ( 
    kode_kecamatan VARCHAR(7) PRIMARY KEY, 
    nama_kecamatan TEXT NOT NULL
     ); 
CREATE TABLE IF NOT EXISTS file_masuk ( 
    nama_file TEXT PRIMARY KEY, sumber TEXT NOT NULL, 
    status TEXT NOT NULL, 
    jumlah_baris INTEGER NOT NULL DEFAULT 0, 
    alasan TEXT 
    ); 
CREATE TABLE IF NOT EXISTS ebayar_transaksi ( 
    ntpd TEXT PRIMARY KEY, kode_bayar TEXT NOT NULL, 
    nop TEXT NOT NULL, 
    kode_kecamatan VARCHAR(7) NOT NULL, 
    tahun_pajak INTEGER NOT NULL, 
    kode_insentif TEXT, 
    pokok BIGINT NOT NULL, 
    potongan BIGINT NOT NULL, 
    denda BIGINT NOT NULL, 
    total_bayar BIGINT NOT NULL, 
    dibayar_pada TIMESTAMPTZ NOT NULL, 
    tanggal_wib DATE NOT NULL, 
    target_bank_file TEXT NOT NULL, 
    nama_file TEXT NOT NULL REFERENCES file_masuk(nama_file) ON DELETE CASCADE 
    ); 
CREATE TABLE IF NOT EXISTS bank_transaksi ( 
    id SERIAL PRIMARY KEY, 
    ntpd TEXT NOT NULL, 
    kode_bayar TEXT NOT NULL, 
    tgl_transaksi DATE NOT NULL, 
    jam_transaksi TIME NOT NULL, 
    tanggal_wib DATE NOT NULL, 
    ominal BIGINT NOT NULL, 
    status TEXT NOT NULL, 
    nama_file TEXT NOT NULL REFERENCES file_masuk(nama_file) ON DELETE CASCADE );
CREATE INDEX IF NOT EXISTS idx_bank_transaksi_ntpd ON bank_transaksi(ntpd); 
CREATE INDEX IF NOT EXISTS idx_bank_transaksi_nama_file ON bank_transaksi(nama_file); 
CREATE TABLE IF NOT EXISTS rekon_transaksi ( 
    ntpd TEXT PRIMARY KEY, 
    kode_bayar TEXT, 
    tanggal_wib DATE NOT NULL, 
    nominal_ebayar BIGINT, 
    nominal_bank BIGINT, 
    status_rekon TEXT NOT NULL 
    ); 
CREATE TABLE IF NOT EXISTS penerimaan_harian ( 
    tanggal_wib DATE NOT NULL, 
    kode_kecamatan VARCHAR(7) NOT NULL, 
    nama_kecamatan TEXT, 
    jumlah_transaksi INTEGER NOT NULL, 
    pokok BIGINT NOT NULL, 
    potongan BIGINT NOT NULL, 
    denda BIGINT NOT NULL, 
    total_bayar BIGINT NOT NULL, PRIMARY KEY (tanggal_wib, kode_kecamatan) 
    );