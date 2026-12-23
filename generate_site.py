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
<meta name="google-site-verification" content="v0JqivUHinqHTLNCj8EbA3E6-SOHJxBaz8lLfopcryo" />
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
{"@type":"WebSite","name":"高知空港連絡バス 統合時刻表","url":"https://bus.info.brandkochi.jp/","inLanguage":["ja","en","zh-CN"],"publisher":{"@type":"Organization","@id":"https://brandkochi.jp/#organization","name":"株式会社ブランド高知","url":"https://brandkochi.jp/"}},
{"@type":"WebPage","name":"高知空港バス時刻表｜高知龍馬空港連絡バス統合時刻表（高知駅・はりまや橋）","url":"https://bus.info.brandkochi.jp/","inLanguage":["ja","en","zh-CN"],"about":"高知龍馬空港連絡バスの統合時刻表","isPartOf":{"@type":"WebSite","url":"https://bus.info.brandkochi.jp/"}},
{"@type":"FAQPage","mainEntity":[
{"@type":"Question","name":"高知龍馬空港への連絡バスはどの会社が運行していますか？","acceptedAnswer":{"@type":"Answer","text":"とさでん交通と高知駅前観光の2社が運行しています。本サイトでは2社の時刻表を時刻順に統合して表示しています。"}},
{"@type":"Question","name":"高知市内から高知空港行きのバスはどこから乗れますか？","acceptedAnswer":{"@type":"Answer","text":"高知駅バスターミナル、はりまや橋などから乗車できます。本サイトの空港行き表示で、高知駅バスターミナル発・はりまや橋発・高知龍馬空港着の時刻を確認できます。"}},
{"@type":"Question","name":"この時刻表は公式サイトですか？","acceptedAnswer":{"@type":"Answer","text":"いいえ。各バス会社・空港の公式サイトではありません。とさでん交通・高知駅前観光が公開する公式GTFSデータを、ライセンス（CC BY 4.0）に準拠して取得・加工し、毎日自動更新しています。最新情報は各社公式サイトでご確認ください。"}},
{"@type":"Question","name":"航空便が遅延した場合、空港発のバスはどうなりますか？","acceptedAnswer":{"@type":"Answer","text":"高知龍馬空港発の市内行きバスは、航空便の到着遅延に合わせて出発が遅れる場合があります。当日の運行状況や最新情報は各バス会社の公式サイトでご確認ください。"}},
{"@type":"Question","name":"高知龍馬空港で『高知の財布』などのお土産は買えますか？","acceptedAnswer":{"@type":"Answer","text":"はい。高知龍馬空港ビル内売店（ビッグサン）にて、ブランド高知の『高知の財布』などをお取り扱いしています。高知市内では、はりまや橋から徒歩圏の帯屋町にある『一や』や、公式オンラインストアでもお買い求めいただけます。"}}
]}]}
</script>
<style>
body{font-family:-apple-system,'Hiragino Sans','Noto Sans JP',sans-serif;margin:0;background:#f7f5ef;color:#1c2b33}
header{background:#0f5e73;color:#fff;padding:18px 16px}
.header-inner{max-width:760px;margin:0 auto;display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap}
header h1{margin:0;font-size:20px;line-height:1.35}header p{margin:6px 0 0;font-size:13px;opacity:.92;line-height:1.5}
.lang-switch{display:flex;gap:4px;align-items:center;flex-shrink:0}
.lang-btn{font-size:12px;padding:4px 9px;border-radius:999px;border:1px solid rgba(255,255,255,.45);background:transparent;color:#fff;cursor:pointer}
.lang-btn.active{background:#fff;color:#0f5e73;border-color:#fff;font-weight:700}
main{max-width:760px;margin:0 auto;padding:16px}
.controls{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:12px}
button,input[type=date]{font-size:15px;padding:8px 14px;border-radius:8px;border:1px solid #b9cdd2;background:#fff}
.controls button{cursor:pointer}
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
.legend{font-size:12px;color:#334;margin:8px 0 8px}
.wrap{overflow-x:auto;border-radius:8px;border:1px solid #e5e0d2}
.synergy-card{margin-top:20px;background:#fff;border:1px solid #d7dee0;border-left:4px solid #0f5e73;border-radius:10px;padding:16px 18px;box-shadow:0 2px 8px rgba(15,94,115,.06)}
.synergy-label{font-size:11px;letter-spacing:.08em;color:#0f5e73;font-weight:700;margin:0 0 6px}
.synergy-title{font-size:15px;font-weight:700;color:#1c2b33;margin:0 0 6px;line-height:1.45}
.synergy-text{font-size:13px;color:#44525a;margin:0 0 12px;line-height:1.7}
.synergy-actions{display:flex;gap:8px;flex-wrap:wrap}
.synergy-btn{display:inline-block;font-size:13px;font-weight:600;padding:8px 14px;border-radius:6px;text-decoration:none;border:1px solid #0f5e73;color:#0f5e73;background:#fff}
.synergy-btn.primary{background:#0f5e73;color:#fff}
section{margin-top:22px;font-size:14px;line-height:1.8}section h2{font-size:16px;margin:0 0 8px}
.faq-list{display:flex;flex-direction:column;gap:10px;margin:0;padding:0;list-style:none}
.faq-item{background:#fff;border:1px solid #e5e0d2;border-radius:8px;padding:12px 14px}
.faq-item dt{font-size:14px;font-weight:700;color:#1c2b33;margin-bottom:4px}
.faq-item dd{font-size:13px;color:#44525a;margin:0;line-height:1.7}
footer{font-size:12px;color:#556;padding:16px;line-height:1.8;max-width:760px;margin:0 auto}
footer a{color:#0f5e73}
</style></head><body>
<header><div class="header-inner">
<div>
<h1 id="hdr-title">高知空港連絡バス 統合時刻表</h1>
<p id="hdr-sub">高知龍馬空港⇔高知駅・はりまや橋｜とさでん交通＋高知駅前観光を時刻順に統合（毎日自動更新）</p>
</div>
<div class="lang-switch" role="group" aria-label="Language">
<button type="button" class="lang-btn active" data-lang="ja">日本語</button>
<button type="button" class="lang-btn" data-lang="en">EN</button>
<button type="button" class="lang-btn" data-lang="zh">中文</button>
</div>
</div></header>
<main>
<div class="controls">
<input type="date" id="date">
<button id="btn-airport" class="active">空港行き</button>
<button id="btn-city">市内行き</button>
</div>
<p class="legend" id="legend"><span class="via-toubu">東部自動車道経由</span> は下線で表示しています。</p>
<div class="wrap"><table id="tbl"></table></div>

<aside class="synergy-card" id="synergy-card" aria-label="高知のお土産・取扱店案内">
<p class="synergy-label" id="syn-label">KOCHI SOUVENIR &amp; SHOP GUIDE</p>
<p class="synergy-title" id="syn-title">ご出発前のお土産に</p>
<p class="synergy-text" id="syn-text">高知龍馬空港ビル内売店（ビッグサン）にて、ブランド高知の『高知の財布』などをお取り扱いしています。</p>
<div class="synergy-actions">
<a class="synergy-btn primary" id="syn-shop" href="https://brandkochi.jp/shoplist?utm_source=bus_timetable&amp;utm_medium=referral&amp;utm_campaign=airport_bus" target="_blank" rel="noopener">取扱店・詳細を見る</a>
<a class="synergy-btn" id="syn-ec" href="https://shop.brandkochi.com/?utm_source=bus_timetable&amp;utm_medium=referral&amp;utm_campaign=airport_bus" target="_blank" rel="noopener">公式オンラインストア</a>
</div>
</aside>

<section>
<h2 id="about-title">高知龍馬空港連絡バス時刻表について</h2>
<p id="about-text">高知龍馬空港（高知空港）と高知市内を結ぶ連絡バスは、とさでん交通と高知駅前観光の2社が運行しています。会社ごとに時刻表が分かれているため、本サイトでは空港行き（高知駅バスターミナル発・はりまや橋発→高知龍馬空港着）と市内行き（高知龍馬空港発→はりまや橋・高知駅バスターミナル着）を時刻順に統合して表示しています。日付を選ぶと、その日の発着時刻を確認できます。</p>
</section>

<section>
<h2 id="faq-title">よくあるご質問</h2>
<dl class="faq-list" id="faq-list">
<div class="faq-item"><dt>高知龍馬空港への連絡バスはどの会社が運行していますか？</dt><dd>とさでん交通と高知駅前観光の2社が運行しています。本サイトでは2社の時刻表を時刻順に統合して表示しています。</dd></div>
<div class="faq-item"><dt>高知市内から高知空港行きのバスはどこから乗れますか？</dt><dd>高知駅バスターミナル、はりまや橋などから乗車できます。本サイトの空港行き表示で、高知駅バスターミナル発・はりまや橋発・高知龍馬空港着の時刻を確認できます。</dd></div>
<div class="faq-item"><dt>この時刻表は公式サイトですか？</dt><dd>いいえ。各バス会社・空港の公式サイトではありません。とさでん交通・高知駅前観光が公開する公式GTFSデータを、ライセンス（CC BY 4.0）に準拠して取得・加工し、毎日自動更新しています。最新情報は各社公式サイトでご確認ください。</dd></div>
<div class="faq-item"><dt>航空便が遅延した場合、空港発のバスはどうなりますか？</dt><dd>高知龍馬空港発の市内行きバスは、航空便の到着遅延に合わせて出発が遅れる場合があります。当日の運行状況や最新情報は各バス会社の公式サイトでご確認ください。</dd></div>
<div class="faq-item"><dt>高知龍馬空港で『高知の財布』などのお土産は買えますか？</dt><dd>はい。高知龍馬空港ビル内売店（ビッグサン）にて、ブランド高知の『高知の財布』などをお取り扱いしています。高知市内では、はりまや橋から徒歩圏の帯屋町にある『一や』や、公式オンラインストアでもお買い求めいただけます。</dd></div>
</dl>
</section>
<noscript><p>時刻表の表示にはJavaScriptが必要です。各社の公式サイトでも時刻表を確認できます。</p></noscript>
</main>
<footer id="foot">本サイトは、とさでん交通・高知駅前観光が公開する公式GTFSデータを、ライセンス（CC BY 4.0）に準拠して取得・加工し、2社分を時刻順に統合して提供しています。<br>運営：<a href="https://brandkochi.jp/?utm_source=bus_timetable&amp;utm_medium=referral&amp;utm_campaign=airport_bus">株式会社ブランド高知</a>（制作：<a href="https://facebook.com/nakajimasyo1">Shoichi Nakajima</a>）。各バス会社・空港の公式サイトではありません。<br><a href="https://www.tosaden.co.jp/">とさでん交通</a>／<a href="https://kochiekimaekanko.jp/airportbus/">高知駅前観光</a></footer>
<script>
const UTM='utm_source=bus_timetable&utm_medium=referral&utm_campaign=airport_bus';
const I18N={
  ja:{
    htmlLang:'ja',
    title:'高知空港連絡バス 統合時刻表',
    sub:'高知龍馬空港⇔高知駅・はりまや橋｜とさでん交通＋高知駅前観光を時刻順に統合（毎日自動更新）',
    toAirport:'空港行き',
    toCity:'市内行き',
    legend:'<span class="via-toubu">東部自動車道経由</span> は下線で表示しています。',
    thCompany:'運行会社',
    thVia:'経由',
    colsAirport:[['高知駅バスターミナル','高知駅BT発'],['はりまや橋','はりまや橋発'],['高知龍馬空港','空港着']],
    colsCity:[['高知龍馬空港','空港発'],['はりまや橋観光バスターミナル','はりまや橋着'],['高知駅バスターミナル','高知駅BT着']],
    noData:'この日のデータはまだありません',
    companies:{'とさでん交通':'とさでん交通','高知駅前観光':'高知駅前観光'},
    viaLabel:v=>v==='東部自動車道'?'東部自動車道経由':(v?v+'経由':'—'),
    synLabel:'高知のお土産・取扱店案内',
    synAirportTitle:'ご出発前のお土産に',
    synAirportText:'高知龍馬空港ビル内売店（ビッグサン）にて、ブランド高知の『高知の財布』などをお取り扱いしています。',
    synCityTitle:'高知市内へようこそ',
    synCityText:'はりまや橋から徒歩圏・帯屋町『一や』にて、ブランド高知の『高知の財布』の実物をご覧いただけます。',
    synShopBtn:'取扱店・詳細を見る',
    synEcBtn:'公式オンラインストア',
    shopUrl:'https://brandkochi.jp/shoplist?'+UTM,
    ecUrl:'https://shop.brandkochi.com/?'+UTM,
    aboutTitle:'高知龍馬空港連絡バス時刻表について',
    aboutText:'高知龍馬空港（高知空港）と高知市内を結ぶ連絡バスは、とさでん交通と高知駅前観光の2社が運行しています。会社ごとに時刻表が分かれているため、本サイトでは空港行き（高知駅バスターミナル発・はりまや橋発→高知龍馬空港着）と市内行き（高知龍馬空港発→はりまや橋・高知駅バスターミナル着）を時刻順に統合して表示しています。日付を選ぶと、その日の発着時刻を確認できます。',
    faqTitle:'よくあるご質問',
    faqs:[
      ['高知龍馬空港への連絡バスはどの会社が運行していますか？','とさでん交通と高知駅前観光の2社が運行しています。本サイトでは2社の時刻表を時刻順に統合して表示しています。'],
      ['高知市内から高知空港行きのバスはどこから乗れますか？','高知駅バスターミナル、はりまや橋などから乗車できます。本サイトの空港行き表示で、高知駅バスターミナル発・はりまや橋発・高知龍馬空港着の時刻を確認できます。'],
      ['この時刻表は公式サイトですか？','いいえ。各バス会社・空港の公式サイトではありません。とさでん交通・高知駅前観光が公開する公式GTFSデータを、ライセンス（CC BY 4.0）に準拠して取得・加工し、毎日自動更新しています。最新情報は各社公式サイトでご確認ください。'],
      ['航空便が遅延した場合、空港発のバスはどうなりますか？','高知龍馬空港発の市内行きバスは、航空便の到着遅延に合わせて出発が遅れる場合があります。当日の運行状況や最新情報は各バス会社の公式サイトでご確認ください。'],
      ['高知龍馬空港で『高知の財布』などのお土産は買えますか？','はい。高知龍馬空港ビル内売店（ビッグサン）にて、ブランド高知の『高知の財布』などをお取り扱いしています。高知市内では、はりまや橋から徒歩圏の帯屋町にある『一や』や、公式オンラインストアでもお買い求めいただけます。']
    ],
    footFn:d=>'本サイトは、とさでん交通・高知駅前観光が公開する公式GTFSデータを、ライセンス（CC BY 4.0）に準拠して取得・加工し、2社分を時刻順に統合して提供しています。'
      +'<br>出典：'+d.feeds.map(f=>f.company+' 公式GTFS（'+f.feed_version+'）').join('／')
      +'<br>最終更新：'+d.generated_at.replace('T',' ').slice(0,16)
      +'<br>運営：<a href="https://brandkochi.jp/?'+UTM+'">株式会社ブランド高知</a>（制作：<a href="https://facebook.com/nakajimasyo1">Shoichi Nakajima</a>）。各バス会社・空港の公式サイトではありません。空港発の便は航空便の遅延に合わせて出発が遅れる場合があります。最新情報は各社公式サイトでご確認ください。'
      +'<br><a href="https://www.tosaden.co.jp/">とさでん交通</a>／<a href="https://kochiekimaekanko.jp/airportbus/">高知駅前観光</a>'
  },
  en:{
    htmlLang:'en',
    title:'Kochi Airport Bus Timetable',
    sub:'Kochi Ryoma Airport ⇔ Kochi Station / Harimayabashi | Combined schedule for Tosaden &amp; Kochi Ekimae Kanko (updated daily)',
    toAirport:'To Airport',
    toCity:'To City',
    legend:'<span class="via-toubu">Via Tobu Expressway</span> is underlined.',
    thCompany:'Operator',
    thVia:'Route',
    colsAirport:[['高知駅バスターミナル','Kochi Sta. BT'],['はりまや橋','Harimayabashi'],['高知龍馬空港','Airport Arr.']],
    colsCity:[['高知龍馬空港','Airport Dep.'],['はりまや橋観光バスターミナル','Harimayabashi'],['高知駅バスターミナル','Kochi Sta. BT']],
    noData:'No timetable data available for this date.',
    companies:{'とさでん交通':'Tosaden Kotsu','高知駅前観光':'Kochi Ekimae'},
    viaLabel:v=>v==='東部自動車道'?'Tobu Expwy':(v==='南国バイパス'?'Nankoku Bypass':(v||'—')),
    synLabel:'KOCHI SOUVENIR & SHOP GUIDE',
    synAirportTitle:'Before your departure at Kochi Airport',
    synAirportText:'Signature "Kochi Wallet" leather goods by Brand Kochi are available at Big Sun inside Kochi Ryoma Airport.',
    synCityTitle:'Welcome to Kochi City',
    synCityText:'See the "Kochi Wallet" in person at Ichiya in Obiyamachi, a short walk from Harimayabashi.',
    synShopBtn:'View Shop List',
    synEcBtn:'Official Online Store',
    shopUrl:'https://brandkochi.jp/shoplist?lang=en&'+UTM,
    ecUrl:'https://shop.brandkochi.com/?'+UTM,
    aboutTitle:'About this combined timetable',
    aboutText:'Airport shuttle buses between Kochi Ryoma Airport and Kochi City are operated by Tosaden Kotsu and Kochi Ekimae Kanko. This page combines both operators in chronological order so you can check the next bus at a glance.',
    faqTitle:'Frequently Asked Questions',
    faqs:[
      ['Which companies operate the Kochi Airport bus?','Tosaden Kotsu and Kochi Ekimae Kanko operate the shuttle buses. This site combines both timetables in chronological order.'],
      ['Where can I board the bus to Kochi Airport in the city?','You can board at Kochi Station Bus Terminal, Harimayabashi, and other designated stops. Select "To Airport" above to view departure times.'],
      ['Is this an official bus company or airport website?','No. This site is operated by Brand Kochi Co., Ltd. using official open GTFS data (CC BY 4.0) from both operators and is updated daily. Please check the operators’ official sites for the latest service updates.'],
      ['What happens if my flight arrives late?','Airport departures toward Kochi City may be delayed to match late flight arrivals. Please check each operator’s official website for the latest status.'],
      ['Where can I buy the "Kochi Wallet" near the airport or city?','Available at Big Sun inside Kochi Ryoma Airport, Ichiya in Obiyamachi (near Harimayabashi), and our official online store.']
    ],
    footFn:d=>'This site processes official GTFS feeds from Tosaden Kotsu and Kochi Ekimae Kanko under CC BY 4.0 to provide a unified chronological timetable.'
      +'<br>Sources: '+d.feeds.map(f=>f.company+' GTFS ('+f.feed_version+')').join(' / ')
      +'<br>Last updated: '+d.generated_at.replace('T',' ').slice(0,16)+' JST'
      +'<br>Operated by <a href="https://brandkochi.jp/?lang=en&'+UTM+'">Brand Kochi Co., Ltd.</a> (Created by <a href="https://facebook.com/nakajimasyo1">Shoichi Nakajima</a>). Not an official website of either bus operator or the airport. Airport departures may be delayed due to flight delays.'
      +'<br><a href="https://www.tosaden.co.jp/">Tosaden Kotsu</a> / <a href="https://kochiekimaekanko.jp/airportbus/">Kochi Ekimae Kanko</a>'
  },
  zh:{
    htmlLang:'zh-CN',
    title:'高知机场巴士时刻表（综合版）',
    sub:'高知龙马机场 ⇔ 高知站・播磨屋桥｜整合土佐电交通与高知站前观光两家公司班次（每日自动更新）',
    toAirport:'前往机场',
    toCity:'前往市区',
    legend:'<span class="via-toubu">经由东部自动车道</span> 的班次以下划线标示。',
    thCompany:'运营公司',
    thVia:'路线',
    colsAirport:[['高知駅バスターミナル','高知站BT发'],['はりまや橋','播磨屋桥发'],['高知龍馬空港','机场到达']],
    colsCity:[['高知龍馬空港','机场出发'],['はりまや橋観光バスターミナル','播磨屋桥到'],['高知駅バスターミナル','高知站BT到']],
    noData:'暂无该日期的时刻表数据。',
    companies:{'とさでん交通':'土佐电交通','高知駅前観光':'高知站前观光'},
    viaLabel:v=>v==='東部自動車道'?'东部自动车道':(v==='南国バイパス'?'南国绕道':(v||'—')),
    synLabel:'高知伴手礼・合作门店指南',
    synAirportTitle:'出发前的高知伴手礼推荐',
    synAirportText:'在高知龙马机场航站楼内商店（Big Sun），可购买品牌高知的代表作「高知钱包」等商品。',
    synCityTitle:'欢迎来到高知市区',
    synCityText:'在距离播磨屋桥步行可达的带屋町「一や（Ichiya）」，可现场选购「高知钱包」。',
    synShopBtn:'查看销售据点',
    synEcBtn:'前往官方商城',
    shopUrl:'https://brandkochi.jp/shoplist?lang=zh&'+UTM,
    ecUrl:'https://shop.brandkochi.com/?'+UTM,
    aboutTitle:'关于本综合时刻表',
    aboutText:'往返高知龙马机场与高知市区的接驳巴士由土佐电交通和高知站前观光两家公司共同运营。本页面将两家公司的官方GTFS数据按时间顺序整合，方便一站式查询下一班次。',
    faqTitle:'常见问题',
    faqs:[
      ['高知机场接驳巴士由哪些公司运营？','由土佐电交通和高知站前观光两家公司运营。本网站将两家公司的时刻表按时间顺序合并显示。'],
      ['在高知市区哪里可以乘坐前往机场的巴士？','可在高知站巴士总站、播磨屋桥等站点乘车。点击上方「前往机场」即可查看各站发车时刻。'],
      ['这是巴士公司或机场的官方网站吗？','不是。本网站由株式会社品牌高知运营，依据 CC BY 4.0 许可整合两家公司公开的官方GTFS数据并每日自动更新。最新运行信息请以各运营公司官网为准。'],
      ['如果航班延误，从机场出发的巴士会怎样？','从高知龙马机场发往市区的巴士可能会配合航班到达延误而推迟发车。当日最新信息请查询各巴士公司官网。'],
      ['在高知龙马机场可以买到「高知钱包」吗？','可以。在高知龙马机场内商店（Big Sun）、市区带屋町「一や」以及官方线上商城均可购买。']
    ],
    footFn:d=>'本网站依据 CC BY 4.0 许可整合土佐电交通与高知站前观光公开的官方GTFS数据。'
      +'<br>数据来源：'+d.feeds.map(f=>f.company+' GTFS（'+f.feed_version+'）').join('／')
      +'<br>最后更新：'+d.generated_at.replace('T',' ').slice(0,16)+' JST'
      +'<br>运营：<a href="https://brandkochi.jp/?lang=zh&'+UTM+'">株式会社品牌高知</a>（制作：<a href="https://facebook.com/nakajimasyo1">Shoichi Nakajima</a>）。并非各巴士公司或机场的官方网站。机场出发班次可能因航班延误而调整。'
      +'<br><a href="https://www.tosaden.co.jp/">土佐电交通</a>／<a href="https://kochiekimaekanko.jp/airportbus/">高知站前观光</a>'
  }
};
let DATA=null, dir='to_airport', lang='ja';
const qLang=new URLSearchParams(location.search).get('lang');
if(qLang && I18N[qLang]) lang=qLang;
const $=id=>document.getElementById(id);
function todayJST(){return new Date(Date.now()+9*3600e3).toISOString().slice(0,10)}
function nowHM(){const d=new Date(Date.now()+9*3600e3);return d.toISOString().slice(11,16)}
function applyLang(){
  const L=I18N[lang];
  document.documentElement.lang=L.htmlLang;
  $('hdr-title').textContent=L.title;
  $('hdr-sub').innerHTML=L.sub;
  $('btn-airport').textContent=L.toAirport;
  $('btn-city').textContent=L.toCity;
  $('legend').innerHTML=L.legend;
  $('syn-label').textContent=L.synLabel;
  $('syn-shop').textContent=L.synShopBtn;
  $('syn-shop').href=L.shopUrl;
  $('syn-ec').textContent=L.synEcBtn;
  $('syn-ec').href=L.ecUrl;
  $('about-title').textContent=L.aboutTitle;
  $('about-text').textContent=L.aboutText;
  $('faq-title').textContent=L.faqTitle;
  $('faq-list').innerHTML=L.faqs.map(q=>'<div class="faq-item"><dt>'+q[0]+'</dt><dd>'+q[1]+'</dd></div>').join('');
  document.querySelectorAll('.lang-btn').forEach(b=>b.classList.toggle('active',b.dataset.lang===lang));
  updateSynergyCard();
  if(DATA){
    $('foot').innerHTML=L.footFn(DATA);
    render();
  }
}
function updateSynergyCard(){
  const L=I18N[lang];
  if(dir==='to_airport'){
    $('syn-title').textContent=L.synAirportTitle;
    $('syn-text').textContent=L.synAirportText;
  }else{
    $('syn-title').textContent=L.synCityTitle;
    $('syn-text').textContent=L.synCityText;
  }
}
function render(){
  const L=I18N[lang];
  const date=$('date').value, day=DATA.days[date];
  const cols=dir==='to_airport'?L.colsAirport:L.colsCity;
  let h='<tr><th>'+L.thCompany+'</th>'+cols.map(c=>'<th>'+c[1]+'</th>').join('')+'<th>'+L.thVia+'</th></tr>';
  if(!day){$('tbl').innerHTML=h+'<tr><td colspan="5">'+L.noData+'</td></tr>';return}
  const isToday=date===todayJST(), now=nowHM(); let nextMarked=false;
  for(const t of day[dir]){
    let cls='';
    if(isToday){ if(t.from_dep<now) cls='past'; else if(!nextMarked){cls='next';nextMarked=true} }
    const badge=t.company==='とさでん交通'?'tosaden':'ekimae';
    const compLabel=L.companies[t.company]||t.company;
    h+='<tr class="'+cls+'"><td><span class="badge '+badge+'">'+compLabel+'</span></td>'
      +cols.map(c=>'<td>'+(t.key_stops[c[0]]?t.key_stops[c[0]].dep:'—')+'</td>').join('')
      +(t.via==='東部自動車道' ? '<td class="via-toubu">'+L.viaLabel(t.via)+'</td>' : '<td class="via">'+L.viaLabel(t.via)+'</td>')+'</tr>';
  }
  $('tbl').innerHTML=h;
}
$('btn-airport').onclick=()=>{dir='to_airport';$('btn-airport').classList.add('active');$('btn-city').classList.remove('active');updateSynergyCard();if(DATA)render()};
$('btn-city').onclick=()=>{dir='to_city';$('btn-city').classList.add('active');$('btn-airport').classList.remove('active');updateSynergyCard();if(DATA)render()};
$('date').onchange=()=>{if(DATA)render()};
document.querySelectorAll('.lang-btn').forEach(b=>{
  b.onclick=()=>{lang=b.dataset.lang;applyLang()};
});
applyLang();
fetch('data.json').then(r=>r.json()).then(d=>{
  DATA=d;
  const dates=Object.keys(d.days).sort();
  $('date').min=dates[0];$('date').max=dates[dates.length-1];
  $('date').value=dates.includes(todayJST())?todayJST():dates[0];
  applyLang();
});
</script></body></html>
"""

if __name__ == "__main__":
    main()
