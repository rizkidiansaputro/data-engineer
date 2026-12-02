from pathlib import Path 
from datetime import datetime 
from typing import List, Dict, Any, Tuple 

def parse_bank_file(file_path: Path) -> Tuple[List[Dict[str, Any]], int]: 
    """ 
    Membaca dan memvalidasi file settlement bank CSV. 
    Mengembalikan tuple (daftar_record, jumlah_baris_data). 
    """ 
    with open(file_path, "r", encoding="utf-8-sig", newline="") as f: 
        content = f.read() 
        
        lines = [line.strip() for line in content.splitlines() if line.strip()] 
        if not lines: 
            raise ValueError("File bank kosong") 
            
        header = lines[0] 
        expected_header = "NO;TGL_TRANSAKSI;JAM_TRANSAKSI;NTPD;KODE_BAYAR;NOMINAL;STATUS" 
        if header != expected_header: 
            raise ValueError(f"Header file bank tidak sesuai. Diharapkan: '{expected_header}', ditemukan: '{header}'") 
            
        if len(lines) &lt; 2: 
            raise ValueError("File bank tidak memiliki baris trailer TOTAL") 
            
        trailer_line = lines[-1] 
        trailer_parts = trailer_line.split(";") 
        if len(trailer_parts) != 3 or trailer_parts[0] != "TOTAL": 
            raise ValueError("Baris trailer tidak sesuai format TOTAL; <jumlah_baris>;<total_sukses>")

        try: 
            expected_count = int(trailer_parts[1]) 
            expected_total_sukses = int(trailer_parts[2]) 
        except ValueError: 
            raise ValueError("Nilai trailer TOTAL bukan integer valid") 
            
        data_lines = lines[1:-1] 
        if len(data_lines) != expected_count: 
            raise ValueError(f"Jumlah baris data ({len(data_lines)}) tidak cocok dengan trailer ({expected_count})") 
            
        records = [] 
        calculated_sukses_nominal = 0 
        
        for idx, line in enumerate(data_lines, start=1): 
            parts = line.split(";") 
            if len(parts) != 7:
                 raise ValueError(f"Baris {idx} memiliki jumlah kolom tidak sesuai: {line}") 
                 
            no_str, tgl_str, jam_str, ntpd_raw, kode_bayar_raw, nominal_raw, status_raw = parts 
            ntpd = ntpd_raw.strip() 
            kode_bayar = kode_bayar_raw.strip() 
            status = status_raw.strip().upper() 
            
            if status not in ("SUKSES", "REVERSAL"): 
                raise ValueError(f"Baris {idx}: STATUS '{status}' tidak valid") 
            
            try: 
                nominal = int(nominal_raw.replace(".", "")) 
            except ValueError: 
                raise ValueError(f"Baris {idx}: NOMINAL '{nominal_raw}' tidak valid") 
                
            if status == "SUKSES": 
                calculated_sukses_nominal += nominal 
            
            try: 
                tgl_dt = datetime.strptime(tgl_str, "%d/%m/%Y").date() 
                jam_dt = datetime.strptime(jam_str, "%H:%M:%S").time() 
            except ValueError: 
                raise ValueError(f"Baris {idx}: Tanggal/jam '{tgl_str} {jam_str}' tidak valid") 
                
            records.append({ 
                "no": int(no_str), 
                "tgl_transaksi": tgl_dt, 
                "jam_transaksi": jam_dt, 
                "ntpd": ntpd, 
                "kode_bayar": kode_bayar, 
                "nominal": nominal, 
                "status": status 
            }) 
            
        if calculated_sukses_nominal != expected_total_sukses: 
            raise ValueError(f"Total nominal SUKSES ({calculated_sukses_nominal}) tidak cocok dengan trailer ({expected_total_sukses})") 
        
        return records, len(records)