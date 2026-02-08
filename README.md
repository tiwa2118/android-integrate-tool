### Android Integrated Tool

Android アプリ（APK / AAB）の解析・署名・ビルド補助を行う GUI ツールです。  
個人開発プロジェクトであり、特定の企業・組織の公式な製品ではありません。

---

### Features

- APK / AAB の基本情報解析  
- 詳細解析（APK）  
  - Activity / Service / Receiver / Provider の抽出  
  - 起動アクティビティ判定  
- 署名機能  
  - apksigner / jarsigner / keytool を利用  
- AAB → APK 変換（bundletool）  
- GUI ベースで誰でも扱える

---

### Requirements

- Python 3.10+  
- PyQt5  
- Android SDK（aapt2 / apksigner / keytool）  
- Java Runtime（bundletool 用）

---

### Setup

このツールは Android SDK の各種ツールを利用します。  
SDK は再配布できないため、各自の環境で以下を準備してください。

1. Android Studio または build-tools（aapt2 / apksigner）をインストール  
2. jbr（java実行用）を用意  
3. bundletool をダウンロード（公式 GitHub）
4. 例（config.json.example）に合わせる場合、直下に `tools` フォルダを作成
```
mkdir tools
```
5. 1~3をそれぞれ `tools` フォルダへ格納
---

### Config

`config.json` はユーザー環境ごとの設定ファイルです。  
リポジトリには含めていません。

```
cp config.json.example config.json
```

必要に応じてパスを編集してください。

---

### License

MIT License

---

## config.json.example

```
{
  "javaPath": "tools/jbr/bin/java.exe",
  "apksignerJarPath": "tools/buildtools_35.0.0/lib/apksigner.jar",
  "jarsignerPath": "tools/jbr/bin/jarsigner.exe",
  "aaptPath": "tools/buildtools_35.0.0/aapt2.exe",
  "keytoolPath": "tools/jbr/bin/keytool.exe",
  "bundletoolPath": "tools/bundletool/bundletool-all-1.17.2.jar"
}
```
必要に応じてパスの値やtoolの格納場所を編集してください。

---
## How to

### Sign
APK / AAB に署名を付与する機能です。
keystore を指定し、パスワード・エイリアスを入力したうえで、対象ファイルを選択して署名できます。
- Select Keystore: keystore（.jks / .keystore）を選択
- Keystore Password: keystore のパスワード
- Key Alias: 署名に使用するエイリアス
- Select File: 署名対象の APK / AAB を選択
- Sign File: 署名を実行
- Verify Signature: 署名の検証結果を表示

![Tool UI of sign](images/01_sign.png)

---

### APK Analyze
APK を選択して「Analyze」を押すと、アプリの基本情報を解析して表示します。
-	package / appName
-	versionName / versionCode
-	minSdk / targetSdk
-	permissions
-	manifest の基本構造

![Tool UI of apk analyze](images/02_apk_analyze.png)

必要に応じて「Detail analyze」を ON にすると、Activity / Service / Receiver / Provider の一覧も取得できます。

---

### AAB Analyze
AAB を選択して「Analyze AAB」を押すと、bundletool を利用して内部の AndroidManifest を展開し、アプリの基本情報とコンポーネントを解析します。
- package / version
- minSdk / targetSdk
- permissions
- launchable-activity
- Activity / Receiver / Provider の一覧

![Tool UI of apk analyze](images/03_aab_analyze.png)

APK 解析と同じ形式で結果が表示されるため、AAB でも同様にアプリ構造を確認できます。