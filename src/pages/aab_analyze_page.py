from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QFileDialog, QTextEdit, QMessageBox
)
from pathlib import Path
import os
import subprocess
import xml.etree.ElementTree as ET

from config import load_tool_path, save_tool_path
from pages.file_drop import FileDropMixin

flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0

class AABAnalyzePage(FileDropMixin, QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.setup_file_drop({".aab": self.aab_input})
    
    def initUI(self):
        layout = QVBoxLayout()

        # bundletoolパス入力
        self.bundletool_input = QLineEdit()
        self.bundletool_input.setText(str(load_tool_path("bundletoolPath")))
        layout.addWidget(QLabel("bundletool Path:"))
        layout.addWidget(self.bundletool_input)

        btn_select_bundletool = QPushButton("Select bundletool")
        btn_select_bundletool.clicked.connect(self.select_bundletool)
        layout.addWidget(btn_select_bundletool)

        # aabファイル選択
        self.aab_input = QLineEdit()
        layout.addWidget(QLabel("AAB File Path"))
        layout.addWidget(self.aab_input)

        btn_select_aab = QPushButton("Select AAB File")
        btn_select_aab.clicked.connect(self.select_aab)
        layout.addWidget(btn_select_aab)

        # 実行ボタン
        btn_analyze = QPushButton("Analyze AAB")
        btn_analyze.clicked.connect(self.run_analyze)
        layout.addWidget(btn_analyze)

        # 結果表示
        self.resultTextEdit = QTextEdit()
        self.resultTextEdit.setReadOnly(True)
        layout.addWidget(QLabel("AAB Analyze Result:"))
        layout.addWidget(self.resultTextEdit)

        self.setLayout(layout)

    def select_bundletool(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Select bundletool", "", "Executable (*.jar);;All Files (*)"
        )
        if file:
            self.bundletool_input.setText(file)
            save_tool_path("bundletoolPath", file)
    
    def select_aab(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Select APL File", "", "AAB Files (*.aab);;All Files (*)"
        )
        if file:
            self.aab_input.setText(file)

    def parse_dumpManifest_output(self, text: str) -> str:
        try:
            # dumpコマンドから得られるXMLの文字列をElementTreeで解析
            root = ET.fromstring(text)
            ns = {'android': 'http://schemas.android.com/apk/res/android'}  # AndroidのXML名前空間を設定

            # 必須情報の抽出
            package_name = root.attrib.get("package", "N/A")
            version_code = root.attrib.get(f"{{{ns['android']}}}versionCode", "N/A")
            version_name = root.attrib.get(f"{{{ns['android']}}}versionName", "N/A")

            # SDKバージョンの読み取り
            uses_sdk = next(root.iter("uses-sdk"), None)
            if uses_sdk is not None:
                min_sdk = uses_sdk.attrib.get(f"{{{ns['android']}}}minSdkVersion", "N/A")
                target_sdk = uses_sdk.attrib.get(f"{{{ns['android']}}}targetSdkVersion", "N/A")
            else:
                min_sdk = target_sdk = "N/A"

            # パーミッションの抽出
            permissions = [
                perm.attrib.get(f"{{{ns['android']}}}name", "N/A")
                for perm in root.findall("uses-permission")
            ]

            # 結果の整形
            result = [
                f"📦 package: {package_name}",
                f"🔢 versionCode: {version_code}",
                f"🔢 versionName: {version_name}",
                f"📱 sdkVersion: minSdk={min_sdk} / targetSdk={target_sdk}",
                "🔐 permissions:",
            ]

            if permissions:
                result.extend([f" - {perm}" for perm in permissions])
            else:
                result.append("  (なし)")
            
            # --- Activity / Service / Receiver / Provider の抽出 ---
            activities = [
                act.attrib.get(f"{{{ns['android']}}}name")
                for act in root.iter("activity")
            ]

            services = [
                srv.attrib.get(f"{{{ns['android']}}}name")
                for srv in root.iter("service")
            ]

            receivers = [
                rcv.attrib.get(f"{{{ns['android']}}}name")
                for rcv in root.iter("receiver")
            ]

            providers = [
                prv.attrib.get(f"{{{ns['android']}}}name")
                for prv in root.iter("provider")
            ]

            # 起動アクティビティの判定
            launcher_activity = None
            for act in root.iter("activity"):
                for intent in act.iter("intent-filter"):
                    has_main = any(a.attrib.get(f"{{{ns['android']}}}name") == "android.intent.action.MAIN"
                               for a in intent.iter("action"))
                    has_launcher = any(c.attrib.get(f"{{{ns['android']}}}name") == "android.intent.category.LAUNCHER"
                                   for c in intent.iter("category"))
                    if has_main and has_launcher:
                        launcher_activity = act.attrib.get(f"{{{ns['android']}}}name")
                        break

            result.append("\n📂 Components:")

            # 起動アクティビティ
            result.append(" - launchable-activity")
            if launcher_activity:
                result.append(f"    • {launcher_activity}")
            else:
                result.append(f"    • (なし)")
            
            # アクティビティ一覧
            result.append(" - activities:")
            if activities:
                for a in activities:
                    result.append(f"    • {a}")
            else:
                result.append("    • (なし)")

            # サービス一覧
            result.append(" - services:")
            if services:
                for s in services:
                    result.append(f"    • {s}")
            else:
                result.append("    • (なし)")

            # レシーバー一覧
            result.append(" - receivers:")
            if receivers:
                for r in receivers:
                    result.append(f"    • {r}")
            else:
                result.append("    • (なし)")

            # プロバイダー一覧
            result.append(" - providers:")
            if providers:
                for p in providers:
                    result.append(f"    • {p}")
            else:
                result.append("    • (なし)")

            return "\n".join(result)
        except ET.ParseError as e:
            return f"XML解析エラー: {str(e)}"

    def run_analyze(self):
        java_path = load_tool_path("javaPath")
        bundletool_path = Path(self.bundletool_input.text())
        aab_path = Path(self.aab_input.text())

        if not java_path.exists() or not bundletool_path.exists() or not aab_path.exists():
            QMessageBox.warning(self, "パスエラー", "JavaまたはbundletoolまたはAABファイルのパスが無効です")
            return

        try:
            # bundletoolをコマンドラインで実行
            result = subprocess.run(
                [
                    str(java_path.resolve()), "-jar",
                    str(bundletool_path), "dump", "manifest", "--bundle",
                    str(aab_path)
                ],
                capture_output=True,
                text=False,
                creationflags=flags
            )

            # 実行結果を取得
            if result.returncode == 0:
                # 正常に取得した場合: stdoutのXMLを解析
                xml_output = result.stdout.decode("utf-8") 
                formated = self.parse_dumpManifest_output(xml_output)
            else:
                # エラー出力がある場合: stderrを表示
                formated = f"エラー: {result.stderr}"

            # 結果をGUIに表示
            self.resultTextEdit.clear()
            self.resultTextEdit.append(formated)
        except Exception as e:
            QMessageBox.critical(self, "解析エラー", str(e))