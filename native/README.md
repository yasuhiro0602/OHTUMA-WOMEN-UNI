# 大妻生のミカタ — native base

Capacitor 8.6.3 で新規生成したネイティブ土台（他大学の native のコピーではない）。
構築根拠は MIKATA flight checklist。値の照合は
`python3 ~/workspace/mikata-tools/audit_native_vs_sophia.py .` で実施し、
結果は `../BUILD-REPORT-native.md` に記録。

## 仮置き（未確定）
- Bundle ID `com.otsuma.mikata` / 表示名「大妻生のミカタ」: 仮置き。
- Provisioning profile 名 `Otsuma Mikata App Store` / Team `58RP7QNSTN`: 仮置き。
- テーマ色 #9B1B30（Web側仮置き継承）、WebView/スプラッシュ背景 #450c16。
- アイコン/スプラッシュ画像: Web成果物の仮置き画像（東女由来）から生成。

## ブロック事項
- Firebase 未作成のため `ios/App/App/GoogleService-Info.plist` は本物が無い。
  プレースホルダは `GoogleService-Info.plist.PLACEHOLDER` として置いてある。
  本物を置くまで `check-native-prereqs.sh` がビルドを止める（設計どおり）。
  本物配置時に REVERSED_CLIENT_ID を Info.plist の CFBundleURLTypes へ追加すること。
- ログイン（Google+Apple）は Firebase 作成後にしか検証できない（未検証）。

## 手順
1. `./sync-www.sh` で www を最新Web成果物から再生成
2. `npx cap sync ios`
3. `bash check-native-prereqs.sh`（ゲート）
4. CI は repo ルートの `.github/workflows/ios-release.yml`
