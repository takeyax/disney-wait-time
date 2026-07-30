# Disney Wait Board — 公開Web版

東京ディズニーランド／東京ディズニーシーの待ち時間をスマートフォン向けに一覧表示する非公式Webアプリです。

## データ
- Queue-Times.com Real Time API
- 東京ディズニーランド: park ID 274
- 東京ディズニーシー: park ID 275
- Queue-Times.com側のデータ更新目安: 5分

## Renderで公開する手順
1. このフォルダ一式をGitHubのリポジトリへアップロードします。
2. Renderにログインし、`New` → `Blueprint` または `Web Service` を選びます。
3. GitHubのリポジトリを接続します。
4. `render.yaml` を使う場合はBlueprintとして作成します。
5. Web Serviceとして手入力する場合:
   - Runtime: Python 3
   - Build Command: 空欄
   - Start Command: `python server.py`
   - Health Check Path: `/healthz`
   - Instance Type: Free（試用向け）
6. デプロイ完了後、`https://xxxx.onrender.com` のURLが発行されます。

## ローカル起動
Windowsでは `start_windows.bat`、またはコマンドラインから:

    python server.py

`http://localhost:8000` を開きます。

## 公開版の安全面
- `/` と `/index.html` と `/api/waits` と `/healthz` 以外は404にしています。
- `server.py` やREADMEなどをWeb経由で直接取得できないようにしています。
- API取得結果はサーバー側で120秒キャッシュします。

## 注意
- 非公式アプリです。実際の運営状況は東京ディズニーリゾート公式アプリ・現地案内を最終確認してください。
- Queue-Times.com API利用条件に従い、アプリ内に `Powered by Queue-Times.com` のリンク表示が必要です。
- Render Free Web Serviceは一定時間アクセスがないと休止し、次回アクセス時に起動待ちが発生することがあります。
