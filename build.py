#!/usr/bin/env python3
"""高知空港連絡バス統合時刻表 試作ビルダー
2社の公式GTFSを取得済みzipから読み、指定日の便を統合してJSON+HTMLを生成する。
Cloudflare Worker版ではこの処理をCronで毎日実行し、結果をKVに保存する想定。
"""
import csv, io, json, sys, zipfile
from datetime import date, datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))
FEEDS = [
    ("とさでん交通", "tosaden.zip", "https://www.tosaden.co.jp/"),
    ("高知駅前観光", "ekimae.zip", "https://kochiekimaekanko.jp/airportbus/"),
]
KEY_STOPS = ["高知駅バスターミナル", "はりまや橋", "はりまや橋観光バスターミナル", "高知龍馬空港"]

def read_csv(zf, name):
    raw = zf.read(name).decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(raw)))

def active_services(zf, target):
    wd = ["monday","tuesday","wednesday","thursday","friday","saturday","sunday"][target.weekday()]
    active = set()
    for row in read_csv(zf, "calendar.txt"):
        if row["start_date"] <= target.strftime("%Y%m%d") <= row["end_date"] and row[wd] == "1":
            active.add(row["service_id"])
    for row in read_csv(zf, "calendar_dates.txt"):
        if row["date"] == target.strftime("%Y%m%d"):
            if row["exception_type"] == "1":
                active.add(row["service_id"])
            elif row["exception_type"] == "2":
                active.discard(row["service_id"])
    return active

def hhmm(t):
    return t[:5] if t else None

def parse_feed(company, path, url, target):
    zf = zipfile.ZipFile(path)
    info = read_csv(zf, "feed_info.txt")[0]
    stops = {r["stop_id"]: r["stop_name"] for r in read_csv(zf, "stops.txt")}
    active = active_services(zf, target)
    trips = {r["trip_id"]: r for r in read_csv(zf, "trips.txt") if r["service_id"] in active}
    by_trip = {}
    for r in read_csv(zf, "stop_times.txt"):
        if r["trip_id"] in trips:
            by_trip.setdefault(r["trip_id"], []).append(r)
    out = []
    for trip_id, rows in by_trip.items():
        rows.sort(key=lambda r: int(r["stop_sequence"]))
        trip = trips[trip_id]
        direction = "to_airport" if trip["direction_id"] == "0" else "to_city"
        key = {}
        for r in rows:
            name = stops.get(r["stop_id"], "")
            if name in KEY_STOPS and name not in key:
                key[name] = {"arr": hhmm(r["arrival_time"]), "dep": hhmm(r["departure_time"])}
        first, last = rows[0], rows[-1]
        via = "東部自動車道" if "東部自動車道" in trip["trip_headsign"] else ("南国バイパス" if "南国" in trip["trip_headsign"] else "")
        out.append({
            "company": company,
            "direction": direction,
            "via": via,
            "from": stops.get(first["stop_id"], ""),
            "from_dep": hhmm(first["departure_time"]),
            "to": stops.get(last["stop_id"], ""),
            "to_arr": hhmm(last["arrival_time"]),
            "key_stops": key,
            "service_id": trip["service_id"],
        })
    meta = {
        "company": company, "source_url": url,
        "feed_version": info.get("feed_version"),
        "feed_start": info.get("feed_start_date"), "feed_end": info.get("feed_end_date"),
        "active_services": sorted(active), "trips": len(out),
    }
    return meta, out

def main():
    target = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.now(JST).date()
    metas, all_trips = [], []
    for company, path, url in FEEDS:
        meta, trips = parse_feed(company, path, url, target)
        metas.append(meta); all_trips.extend(trips)
    all_trips.sort(key=lambda t: t["from_dep"])
    data = {
        "date": target.isoformat(),
        "generated_at": datetime.now(JST).isoformat(timespec="seconds"),
        "feeds": metas,
        "to_airport": [t for t in all_trips if t["direction"] == "to_airport"],
        "to_city": [t for t in all_trips if t["direction"] == "to_city"],
    }
    with open("timetable.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(json.dumps({"date": data["date"], "feeds": metas,
                      "to_airport": len(data["to_airport"]), "to_city": len(data["to_city"])},
                     ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
