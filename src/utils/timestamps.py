from datetime import datetime, timezone


def utc_now_iso():
    return datetime.now(timezone.utc).isoformat()


def add_timestamps(data, created=True):
    now = utc_now_iso()
    if created:
        data["created_at"] = now
    data["updated_at"] = now
    return data
