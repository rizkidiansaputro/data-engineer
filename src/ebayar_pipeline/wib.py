# from datetime import date, datetime, timedelta, timezone

# # WIB tidak mengenal daylight saving, jadi offset tetap cukup (tanpa tzdata).
# WIB = timezone(timedelta(hours=7), "WIB")


# def tanggal_wib(moment: datetime) -> date:
#     return moment.astimezone(WIB).date()

from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7)) 

def parse_iso_datetime(dt_str: str) -> datetime: 
    """Parse string RFC 3339 dengan timezone offset.""" 
    dt = datetime.fromisoformat(dt_str) 
    if dt.tzinfo is None: 
        raise ValueError("dibayar_pada wajib memiliki timezone offset") 
        return dt 
        
def to_wib(dt: datetime) -> datetime: 
    """Konversi datetime ke timezone WIB (Asia/Jakarta, UTC+7)."""
     return dt.astimezone(WIB) 
     
def get_wib_date_str(dt: datetime) -> str: 
    """Ekstrak tanggal WIB dalam format YYYY-MM-DD."""
    wib_dt = to_wib(dt) 
    return wib_dt.strftime("%Y-%m-%d") 
    
def get_target_bank_file(dibayar_pada: datetime) -> str:
     """ 
     Menghitung nama file settlement bank target untuk transaksi e-Bayar. 
     Bank cut-off pukul 23:00 WIB. 
     - Transaksi &gt;= 23:00:00 WIB masuk file settlement tanggal berikutnya (SETTLE_YYYYMMDD_next.csv). 
     - Transaksi &lt; 23:00:00 WIB masuk file settlement tanggal yang sama (SETTLE_YYYYMMDD_same.csv). 
     """ 
     wib_dt = to_wib(dibayar_pada) 
     if wib_dt.hour &gt;= 23: 
        target_date = wib_dt.date() + timedelta(days=1) 
    else: 
        target_date = wib_dt.date() 
        
    return f"SETTLE_{target_date.strftime('%Y%m%d')}.csv"