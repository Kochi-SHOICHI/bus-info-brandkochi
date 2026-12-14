# bus.info.brandkochi.jp 高知空港連絡バス統合時刻表

とさでん交通と高知駅前観光の公式GTFSを毎日取得し、時刻順に統合した非公式時刻表を
Cloudflare Pagesで公開する。完全無料構成（GitHub Actions + Cloudflare Pages無料枠）。

## 構成

- `build.py` — GTFS解析（日付ごとのダイヤ判定・統合）
- `generate_site.py` — 2社のGTFSを取得し、今日から30日分の `site/data.json` と `site/index.html` を生成
- `.github/workflows/deploy.yml` — 毎日04:00 JSTに生成してCloudflare Pagesへデプロイ

生成に失敗した場合（GTFS取得失敗・便数異常）はワークフローが失敗し、前回の公開版がそのまま残る。

## 初回セットアップ（1回だけ）

1. GitHubにリポジトリを作り、このフォルダをpushする
2. Cloudflareアカウント（無料）を作り、Pagesプロジェクト `bus-info-brandkochi` を作成する
3. CloudflareでAPIトークン（Pages編集権限）を作り、GitHubリポジトリのSecretsに
   `CLOUDFLARE_API_TOKEN` と `CLOUDFLARE_ACCOUNT_ID` を登録する
4. GitHub Actionsを手動実行（workflow_dispatch）して初回デプロイする
5. Cloudflare Pagesのカスタムドメインに `bus.info.brandkochi.jp` を追加し、
   XserverのDNSに表示されたCNAMEレコード（bus.info → プロジェクトのpages.dev）を1件追加する
   ※ brandkochi.jp のDNSはXserverのままでよい。ネームサーバー移行は不要で、メールにも影響しない

## 注意

- 非公式であること・出典・最終更新日時をページに明記している
- ライセンス確認済み（2026-12-14、GTFSデータリポジトリ）：両社の空港連絡バスGTFSとも CC BY 4.0。ページ出典に「CC BY 4.0」を明記済み
- 空港発の便は航空便遅延で出発が遅れる場合がある（ページにも明記）
