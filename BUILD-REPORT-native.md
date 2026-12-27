# 大妻女子大学 MIKATA — ネイティブ土台構築レポート（フェーズ3）

- 作成日: 2026-12-24
- 証拠の種類: **机上のみ**（Capacitor CLI生成・設定値監査・ハッシュ照合）。実機・CIビルド・ログインの検証は一切していない。「完成」とは言わない。
- push先想定リポジトリ: https://github.com/yasuhiro0602/OHTUMA-WOMEN-UNI.git（綴り OHTUMA のまま）。**push はしていない。TestFlight アップロードもしていない。**
- 土台生成: Capacitor 8.6.3 CLI で `~/workspace/otsuma-no-mikata/native/` に新規生成（`cap init` + `cap add ios`）。他大学の native ディレクトリのコピーはしていない。共通部品の campus-fence プラグインだけはシリーズ共通コード（上智とバイト同一、監査WARN 0）を配置した。

## 仮置き値（未確定）

| 項目 | 値 | 状態 |
|---|---|---|
| Bundle ID | `com.otsuma.mikata` | **確定（2026-12-27、康裕が承認）**。Firebase iOS登録・App ID・プロファイル作成済み |
| ストア表示名 | 「大妻生のミカタ」 | **仮置き・未確定**（Web側タイトルと同一） |
| DEVELOPMENT_TEAM | `58RP7QNSTN` | 仮置き（シリーズのチームID） |
| Provisioning profile 名 | `Otsuma Mikata App Store` | **作成済み（2026-12-27）**。実物検証：application-identifier `58RP7QNSTN.com.otsuma.mikata`、有効期限 2027-12-14 |
| テーマカラー | #9B1B30 | Web側仮置き（東女えんじ系）を継承・**仮置き** |
| WebView/スプラッシュ背景 | #450c16 | Web側 critical-bg と同一色 |
| アイコン/スプラッシュ | Web成果物の仮置き画像から @capacitor/assets で生成 | 大妻専用画像は未作成・**要差替** |

## チェックリスト充足状況

| # | 項目 | 状態 |
|---|---|---|
| 0 | 値監査 `audit_native_vs_sophia.py` を初回ビルド前に実行 | ✅ 実行済み（結果は下記） |
| A3 | sync-www が index の全参照ファイルを www へコピー（除外は sw.js / manifest.webmanifest のみ、repo外参照なし） | ✅ courses-light.js、courses-rich-1〜8.js、plan-meta.js、deferred-i18n.js、deferred-regplan.js、firebase-config.js、version.json、campus-map.jpg、splash-v4.jpg、favicon.ico、index/terms/privacy.html、icons 4種を列挙し、欠けたら abort する形 |
| B | skipNativeAuth | ✅ `true`（上智確定値） |
| B | CapacitorHttp | ✅ config に入れていない（OFF。enabled:true なし） |
| B | backgroundColor | ✅ #450c16 |
| B | splash | ✅ `launchShowDuration` キー無し（省略）、`launchAutoHide: false`、上智 round47 形式 |
| B | Info.plist 言語 | ✅ CFBundleDevelopmentRegion=`ja`、CFBundleLocalizations=`[ja, en]` |
| B | 許可説明文（日本語） | ✅ NSCameraUsageDescription / NSLocationWhenInUseUsageDescription / NSLocationAlwaysAndWhenInUseUsageDescription を上智の確定文面で設定。UIBackgroundModes に location + remote-notification |
| B | Sign in with Apple | ✅ App.entitlements に `com.apple.developer.applesignin`、pbxproj に CODE_SIGN_ENTITLEMENTS（Debug/Release） |
| B | GoogleService-Info.plist | ✅ **本物配置済み（2026-12-27）**。Firebase プロジェクト `otsuma-mikata`（a2023001softbank0602@gmail.com で作成）の iOS アプリ（com.otsuma.mikata）用 plist を実物照合のうえ配置し、プレースホルダは削除。他大学の plist は流用していない |
| B | REVERSED_CLIENT_ID スキーム | ✅ 本物 plist の REVERSED_CLIENT_ID を Info.plist の CFBundleURLTypes に追加済み（2026-12-27）。`check-native-prereqs.sh` 通過 |
| C | 署名は pbxproj 側 | ✅ Release に Manual / "Apple Distribution" / DEVELOPMENT_TEAM / PROVISIONING_PROFILE_SPECIFIER を設定 |
| C | workflow | ✅ `.github/workflows/ios-release.yml`（repoルート）: runs-on `macos-latest`、node-version 22、pod install なし（SPM）、xcodebuild への署名上書きなし。prereq ゲート step あり |
| — | 依存バージョン | ✅ @capacitor/* 8.6.3 系で上智 package.json と一致（監査で照合） |
| — | Podfile | ✅ なし（SPM構成、CapApp-SPM に MikataCampusFence 登録済み） |

## 監査結果（audit_native_vs_sophia.py、机上）

- 初回（2026-12-24）: **hard: 1件**（GoogleService-Info.plist 未配置。Firebase 未作成のため意図的）
- **再実行（2026-12-27、本物 plist 配置後）: hard: 0件**（出力「OK: 上智の確定値と一致」、終了コード 0）。`check-native-prereqs.sh` も OK。
- **WARN: 0件**（CampusFencePlugin.swift は上智と差分 0 行。ただし設定監査の範囲外のコード層・実機クラッシュは否定できない＝未照合事項として扱う）

## verify-www 結果（机上）

- `tools/verify-www.sh <Web成果物の期待セット> native/www` → **MATCH**（ファイル一覧＋SHA256 全一致）
- 同梱 www の index.html MD5: `34c59400b8ea0cb9cc6179fa45db42cd`（Web成果物 index と同一、SW VERSION 刻印 `34c59400b8` とも一致）
- **2026-12-24 仕上げ（UNIPAシラバス join）後に再実施**: `native/sync-www.sh` で www を組み直し、`tools/verify-www.sh` → **MATCH**（再確認）。同梱 www の index.html MD5 は `9d97b73633394455918506657971934d`（join 後の Web成果物 index と同一、SW VERSION 刻印 `9d97b73633` とも一致）。ネイティブ設定値（Bundle ID・署名・plist プレースホルダ等）は変更していない。
- **2026-12-27（Firebase 実値反映後）に再実施**: firebase-config.js と index.html の firebaseConfig に実値を入れ、`native/sync-www.sh` で www を組み直し、`tools/verify-www.sh` → **MATCH**。同梱 www の index.html MD5 は `56ad9806b37caa0f2966ffba7147bf17`。

## アプリ内アップデート告知（机上確認）

- Web側の実装は Firestore `announce/appVersion` の latest/min と比較する方式（東女由来、index.html 内に実装あり）。Firestore SDK 経由の読み取りのため、Sophia の version.json plain-fetch 型 CORS 問題は構造上発生しない。
- `version.json`（latest/min ともに 1.0.0）も sync-www で www に同梱済み。
- **ただし Firestore の announce ドキュメントは未作成で、現状ダイアログは発火しない。** 発火確認はドキュメント作成後（初期値 latest=1/min=0 の想定）。

## 仮置き・未検証事項の一覧

1. **ログイン（Google+Apple）は未検証**。Firebase 接続設定は実値で揃えたが、実機でのサインイン完了は未確認。ログインは完成条件であり、実機確認まで「未検証」と明記する。
2. Firebase: プロジェクト `otsuma-mikata` 作成済み、本物 plist 配置済み、REVERSED_CLIENT_ID 設定済み。APIキー HTTP リファラへの Capacitor オリジン登録・Identity Toolkit プローブは未実施（要確認）。
3. Bundle ID は確定（2026-12-27）。App ID / profile / ASC アプリ「大妻生のミカタ」作成済み。GitHub Secrets 7件はキット（`otsuma-secrets-kit.zip`）を作成済みで、登録は康裕のPCで register-secrets.ps1 を実行する形（未実施）。
4. CI ビルド未実行（push 前）。署名・Archive の成否は未検証。
5. アイコン/スプラッシュは仮置き画像（東女由来）からの生成。大妻専用画像への差替が必要。起動画面に「非公式」注記は焼き込んでいない。
6. テーマカラー #9B1B30 は仮置き（Web側から継承）。
7. 実機での表示・セルサイズ・自動出席・口コミ共有は Web フェーズから引き続き未検証。
8. Android 土台は生成していない（シリーズ運用は iOS のみ。本フェーズ対象外として明記）。

## 成果物

- `native/` 一式（Capacitor 8.6.3、iOS/SPM、plugins/campus-fence、sync-www.sh、check-native-prereqs.sh、assets）
- `.github/workflows/ios-release.yml`（repoルート）
- パッケージ zip: **現行 = `otsuma-native-first-20261227-v3.zip`**（repo 形：Web一式＋native（node_modules除く）＋.github。本物 plist・Firebase 実値・再同期 www・更新後レポートを含む。MD5 は納品時に実測してチャットで報告）
  - `otsuma-native-first-20261224-v2.zip`（MD5 `6347c94ce32a79e363f8026991d4b28f`、plist プレースホルダ版）は **do-not-use（superseded by v3）**。
  - 旧 `otsuma-native-first-20261224.zip`（MD5 `4462170d9a340a666cd072285e29b7b4`、シラバス join 前）も **do-not-use（superseded）**。
- Secrets キット: `otsuma-secrets-kit.zip`（distribution.p12 / AuthKey / Otsuma プロファイル / register-secrets.ps1。repo には入れない）
