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
