from datetime import datetime, timezone


def get_utc_now() -> datetime:
    """Возвращает текущее время в формате datetime для зоны UTC.
    
    Returns
        datetime: текущее время в формате datetime для зоны UTC
    """
    
    return datetime.now(tz=timezone.utc).replace(tzinfo=timezone.utc)
