from datetime import date, datetime, timedelta, timezone

# WIB tidak mengenal daylight saving, jadi offset tetap cukup (tanpa tzdata).
WIB = timezone(timedelta(hours=7), "WIB")


def tanggal_wib(moment: datetime) -> date:
    return moment.astimezone(WIB).date()
