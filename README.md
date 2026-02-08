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