#!/usr/bin/env python3
"""bus.info.brandkochi.jp 用 静的サイト生成
2社の公式GTFSを取得し、今日から30日分の統合時刻表JSONとHTMLを site/ に出力する。
GitHub Actionsで毎日実行し、Cloudflare Pagesへデプロイする想定。
"""
import json, os, urllib.request
from datetime import datetime, timedelta
from build import FEEDS, JST, parse_feed

GTFS_URLS = {
    "とさでん交通": "https://api.gtfs-data.jp/v2/organizations/tosaden-kotsu/feeds/GTFS-Tosadentraffic_Airportbus/files/feed.zip?rid=current",
    "高知駅前観光": "https://api.gtfs-data.jp/v2/organizations/kochi-ekimae-kanko/feeds/GTFS-Ekimae_Airportbus/files/feed.zip?rid=current",
}
DAYS = 30

def fetch_feeds():
    for company, path, _ in FEEDS:
        req = urllib.request.Request(GTFS_URLS[company], headers={"User-Agent": "bus.info.brandkochi.jp timetable builder"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
        if len(data) < 5000:
            raise RuntimeError(f"{company}: GTFSが小さすぎる ({len(data)} bytes)")
        with open(path, "wb") as f:
            f.write(data)
        print(f"{company}: {len(data)} bytes")

def main():
    fetch_feeds()
    today = datetime.now(JST).date()
    days, metas = {}, None
    for i in range(DAYS):
        target = today + timedelta(days=i)
        trips, day_metas = [], []
        for company, path, url in FEEDS:
            meta, feed_trips = parse_feed(company, path, url, target)
            day_metas.append(meta); trips.extend(feed_trips)
        trips.sort(key=lambda t: t["from_dep"])
        days[target.isoformat()] = {
            "to_airport": [t for t in trips if t["direction"] == "to_airport"],
            "to_city": [t for t in trips if t["direction"] == "to_city"],
        }
        if metas is None:
            metas = day_metas
    # 検証: 今日の便数が異常に少なければ失敗させ、前回デプロイを保持する
    first = days[today.isoformat()]
    assert len(first["to_airport"]) >= 20 and len(first["to_city"]) >= 20, "便数が異常"
    data = {"generated_at": datetime.now(JST).isoformat(timespec="seconds"),
            "feeds": metas, "days": days}
    os.makedirs("site", exist_ok=True)
    with open("site/data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    with open("site/index.html", "w", encoding="utf-8") as f:
        f.write(HTML)
    with open("site/robots.txt", "w", encoding="utf-8") as f:
        f.write(ROBOTS)
    with open("site/sitemap.xml", "w", encoding="utf-8") as f:
        f.write(SITEMAP.format(lastmod=today.isoformat()))
    print(f"site/ 生成完了: {DAYS}日分, 今日 空港行き{len(first['to_airport'])}便 市内行き{len(first['to_city'])}便")

ROBOTS = """User-agent: *
Allow: /

Sitemap: https://bus.info.brandkochi.jp/sitemap.xml
"""

SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://bus.info.brandkochi.jp/</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
"""

HTML = r"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>高知空港バス時刻表｜高知龍馬空港連絡バス統合時刻表（高知駅・はりまや橋）</title>
<meta name="author" content="Shoichi Nakajima">
<meta name="description" content="高知龍馬空港（高知空港）への連絡バス時刻表。とさでん交通と高知駅前観光の2社分を時刻順に統合し、高知駅バスターミナル・はりまや橋発の空港行きと、空港発の市内行きを1つの表で確認できます。公式GTFSデータ準拠・毎日自動更新。">
<meta name="keywords" content="高知空港,高知龍馬空港,連絡バス,空港バス,時刻表,高知駅,はりまや橋,とさでん交通,高知駅前観光">
<meta name="robots" content="index,follow">
<meta name="theme-color" content="#0f5e73">
<link rel="canonical" href="https://bus.info.brandkochi.jp/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="高知空港連絡バス 統合時刻表">
<meta property="og:title" content="高知空港バス時刻表｜高知龍馬空港連絡バス統合時刻表">
<meta property="og:description" content="とさでん交通と高知駅前観光、2社の高知龍馬空港連絡バスを時刻順に統合。高知駅・はりまや橋⇔高知空港の発着時刻を1つの表で。">
<meta property="og:url" content="https://bus.info.brandkochi.jp/">
<meta property="og:locale" content="ja_JP">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="高知空港バス時刻表｜高知龍馬空港連絡バス統合時刻表">
<meta name="twitter:description" content="2社の高知龍馬空港連絡バスを時刻順に統合した時刻表。公式GTFSデータ準拠・毎日自動更新。">
<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[
{"@type":"WebSite","name":"高知空港連絡バス 統合時刻表","url":"https://bus.info.brandkochi.jp/","inLanguage":"ja","publisher":{"@type":"Organization","name":"株式会社ブランド高知"}},
{"@type":"WebPage","name":"高知空港バス時刻表｜高知龍馬空港連絡バス統合時刻表（高知駅・はりまや橋）","url":"https://bus.info.brandkochi.jp/","inLanguage":"ja","about":"高知龍馬空港連絡バスの統合時刻表"},
{"@type":"FAQPage","mainEntity":[
{"@type":"Question","name":"高知龍馬空港への連絡バスはどの会社が運行していますか？","acceptedAnswer":{"@type":"Answer","text":"とさでん交通と高知駅前観光の2社が運行しています。本サイトでは2社の時刻表を時刻順に統合して表示しています。"}},
{"@type":"Question","name":"高知市内から高知空港行きのバスはどこから乗れますか？","acceptedAnswer":{"@type":"Answer","text":"高知駅バスターミナル、はりまや橋などから乗車できます。本サイトの空港行き表示で、高知駅バスターミナル発・はりまや橋発・高知龍馬空港着の時刻を確認できます。"}},
{"@type":"Question","name":"この時刻表は公式サイトですか？","acceptedAnswer":{"@type":"Answer","text":"いいえ。各バス会社・空港の公式サイトではありません。とさでん交通・高知駅前観光が公開する公式GTFSデータを、ライセンス（CC BY 4.0）に準拠して取得・加工し、毎日自動更新しています。最新情報は各社公式サイトでご確認ください。"}}
]}]}
</script>
<style>
body{font-family:-apple-system,'Hiragino Sans',sans-serif;margin:0;background:#f7f5ef;color:#1c2b33}
header{background:#0f5e73;color:#fff;padding:20px 16px}
header h1{margin:0;font-size:20px}header p{margin:6px 0 0;font-size:13px;opacity:.92}
main{max-width:760px;margin:0 auto;padding:16px}
.controls{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:12px}
button,input[type=date]{font-size:15px;padding:8px 14px;border-radius:8px;border:1px solid #b9cdd2;background:#fff}
button.active{background:#0f5e73;color:#fff;border-color:#0f5e73}
table{width:100%;border-collapse:collapse;background:#fff;font-size:14px}
th,td{padding:7px 8px;border-bottom:1px solid #e5e0d2;text-align:left;white-space:nowrap}
th{background:#eef4f5}
tr.next{background:#fff6d8;font-weight:bold}
tr.past{opacity:.45}
.badge{font-size:11px;padding:2px 7px;border-radius:10px;color:#fff}
.tosaden{background:#2b7a9e}.ekimae{background:#c94f4f}
.via{color:#667;font-size:12px}
.via-toubu{color:#000;font-size:12px;font-weight:600;text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:2px}
.legend{font-size:12px;color:#334;margin:8px 0 0}
.wrap{overflow-x:auto}
section{margin-top:20px;font-size:14px;line-height:1.8}section h2{font-size:16px}
footer{font-size:12px;color:#556;padding:16px;line-height:1.8;max-width:760px;margin:0 auto}
</style></head><body>
<header><h1>高知空港連絡バス 統合時刻表</h1>
<p>高知龍馬空港⇔高知駅・はりまや橋｜とさでん交通＋高知駅前観光を時刻順に統合（毎日自動更新）</p></header>
<main>
<div class="controls">
<input type="date" id="date">
<button id="btn-airport" class="active">空港行き</button>
<button id="btn-city">市内行き</button>
</div>
<p class="legend"><span class="via-toubu">東部自動車道経由</span> は下線で表示しています。</p>
<div class="wrap"><table id="tbl"></table></div>
<section>
<h2>高知龍馬空港連絡バス時刻表について</h2>
<p>高知龍馬空港（高知空港）と高知市内を結ぶ連絡バスは、とさでん交通と高知駅前観光の2社が運行しています。会社ごとに時刻表が分かれているため、本サイトでは空港行き（高知駅バスターミナル発・はりまや橋発→高知龍馬空港着）と市内行き（高知龍馬空港発→はりまや橋・高知駅バスターミナル着）を時刻順に統合して表示しています。日付を選ぶと、その日の発着時刻を確認できます。</p>
</section>
<noscript><p>時刻表の表示にはJavaScriptが必要です。各社の公式サイトでも時刻表を確認できます。</p></noscript>
</main>
<footer id="foot">本サイトは、とさでん交通・高知駅前観光が公開する公式GTFSデータを、ライセンス（CC BY 4.0）に準拠して取得・加工し、2社分を時刻順に統合して提供しています。<br>運営：<a href="https://brandkochi.jp/">株式会社ブランド高知</a>（制作：<a href="https://facebook.com/nakajimasyo1">Shoichi Nakajima</a>）。各バス会社・空港の公式サイトではありません。<br><a href="https://www.tosaden.co.jp/">とさでん交通</a>／<a href="https://kochiekimaekanko.jp/airportbus/">高知駅前観光</a></footer>
<script>
let DATA=null, dir='to_airport';
const $=id=>document.getElementById(id);
function todayJST(){return new Date(Date.now()+9*3600e3).toISOString().slice(0,10)}
function nowHM(){const d=new Date(Date.now()+9*3600e3);return d.toISOString().slice(11,16)}
function render(){
  const date=$('date').value, day=DATA.days[date];
  const cols = dir==='to_airport'
    ? [['高知駅バスターミナル','高知駅BT発'],['はりまや橋','はりまや橋発'],['高知龍馬空港','空港着']]
    : [['高知龍馬空港','空港発'],['はりまや橋観光バスターミナル','はりまや橋着'],['高知駅バスターミナル','高知駅BT着']];
  let h='<tr><th>運行会社</th>'+cols.map(c=>'<th>'+c[1]+'</th>').join('')+'<th>経由</th></tr>';
  if(!day){$('tbl').innerHTML=h+'<tr><td colspan="5">この日のデータはまだありません</td></tr>';return}
  const isToday=date===todayJST(), now=nowHM(); let nextMarked=false;
  for(const t of day[dir]){
    let cls='';
    if(isToday){ if(t.from_dep<now) cls='past'; else if(!nextMarked){cls='next';nextMarked=true} }
    const badge=t.company==='とさでん交通'?'tosaden':'ekimae';
    h+='<tr class="'+cls+'"><td><span class="badge '+badge+'">'+t.company+'</span></td>'
      +cols.map(c=>'<td>'+(t.key_stops[c[0]]?t.key_stops[c[0]].dep:'—')+'</td>').join('')
      +(t.via==='東部自動車道' ? '<td class="via-toubu">東部自動車道経由</td>' : '<td class="via">'+(t.via?t.via+'経由':'—')+'</td>')+'</tr>';
  }
  $('tbl').innerHTML=h;
}
$('btn-airport').onclick=()=>{dir='to_airport';$('btn-airport').classList.add('active');$('btn-city').classList.remove('active');render()};
$('btn-city').onclick=()=>{dir='to_city';$('btn-city').classList.add('active');$('btn-airport').classList.remove('active');render()};
$('date').onchange=render;
fetch('data.json').then(r=>r.json()).then(d=>{
  DATA=d;
  const dates=Object.keys(d.days).sort();
  $('date').min=dates[0];$('date').max=dates[dates.length-1];
  $('date').value=dates.includes(todayJST())?todayJST():dates[0];
  $('foot').innerHTML='本サイトは、とさでん交通・高知駅前観光が公開する公式GTFSデータを、ライセンス（CC BY 4.0）に準拠して取得・加工し、2社分を時刻順に統合して提供しています。'
    +'<br>出典：'+d.feeds.map(f=>f.company+' 公式GTFS（'+f.feed_version+'）').join('／')
    +'<br>最終更新：'+d.generated_at.replace('T',' ').slice(0,16)
    +'<br>運営：<a href="https://brandkochi.jp/">株式会社ブランド高知</a>（制作：<a href="https://facebook.com/nakajimasyo1">Shoichi Nakajima</a>）。各バス会社・空港の公式サイトではありません。空港発の便は航空便の遅延に合わせて出発が遅れる場合があります。最新情報は各社公式サイトでご確認ください。'
    +'<br><a href="https://www.tosaden.co.jp/">とさでん交通</a>／<a href="https://kochiekimaekanko.jp/airportbus/">高知駅前観光</a>';
  render();
});
</script></body></html>
"""

if __name__ == "__main__":
    main()
