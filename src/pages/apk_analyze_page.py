from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QFileDialog, QTextEdit, QMessageBox, QCheckBox
)
from pathlib import Path
import subprocess
import re

from config import load_tool_path, save_tool_path
from pages.file_drop import FileDropMixin

class ApkAnalyzePage(FileDropMixin, QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.setup_file_drop({".apk": self.apk_input})
    
    def initUI(self):
        layout = QVBoxLayout()

        # aaptパス入力
        self.aapt_input = QLineEdit()
        self.aapt_input.setText(str(load_tool_path("aaptPath")))
        layout.addWidget(QLabel("aapt Path:"))
        layout.addWidget(self.aapt_input)

        btn_select_aapt = QPushButton("Select aapt")
        btn_select_aapt.clicked.connect(self.select_aapt)
        layout.addWidget(btn_select_aapt)

        # apkファイル選択
        self.apk_input = QLineEdit()
        layout.addWidget(QLabel("APK File Path"))
        layout.addWidget(self.apk_input)

        btn_select_apk = QPushButton("Select APK File")
        btn_select_apk.clicked.connect(self.select_apk)
        layout.addWidget(btn_select_apk)

        # 詳細解析チェックボックス
        self.detail_check = QCheckBox("Detail analyze (Activity / Service / Receiver)")
        layout.addWidget(self.detail_check)

        # 実行ボタン
        btn_analyze = QPushButton("Analyze APK")
        btn_analyze.clicked.connect(self.run_analyze)
        layout.addWidget(btn_analyze)

        # 結果表示
        self.resultTextEdit = QTextEdit()
        self.resultTextEdit.setReadOnly(True)
        layout.addWidget(QLabel("APK Analyze Result:"))
        layout.addWidget(self.resultTextEdit)

        self.setLayout(layout)

    def select_aapt(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Select aapt.exe", "", "Executable (*.exe);;All Files (*)"
        )
        if file:
            self.aapt_input.setText(file)
            save_tool_path("aaptPath", file)
    
    def select_apk(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Select APL File", "", "APK Files (*.apk);;All Files (*)"
        )
        if file:
            self.apk_input.setText(file)

    def parse_aapt_output(self, text: str) -> str:
        # パッケージ名・バージョン
        pkg_match = re.search(r"package: name='([^']+)'", text)
        ver_match = re.search(r"versionName='([^']+)'", text)
        code_match = re.search(r"versionCode='([^']+)'", text)

        # SDKバージョン
        min_sdk = re.search(r"minSdkVersion:'([^']+)'", text)
        target_sdk = re.search(r"targetSdkVersion:'([^']+)'", text)

        # アプリ名
        label_match = re.search(r"application-label:'([^']+)'", text)
        
        # パーミッション
        permissions = re.findall(r"uses-permission: name='([^']+)'", text)

        # Activity/Service/Receiverの抽出
        launchable = re.search(r"launchable-activity:\s+name='([^']+)'", text)
        other_activities = re.findall(r"other-activities:\s+name='([^']+)'", text)
        other_services = re.findall(r"other-services:\s+name='([^']+)'", text)
        other_receivers = re.findall(r"other-receivers:\s+name='([^']+)'", text)

        # 整形して返す
        result = []
        result.append(f"📦 package: {pkg_match.group(1) if pkg_match else 'N/A'}")
        result.append(f"🏷 appName: {label_match.group(1) if label_match else 'N/A'}")
        result.append(f"🔢 versionName: {ver_match.group(1) if ver_match else 'N/A'}")
        result.append(f"🔢 versionCode: {code_match.group(1) if code_match else 'N/A'}")

        sdk_text = f"minSdk={min_sdk.group(1) if min_sdk else 'N/A'} / targetSdk={target_sdk.group(1) if target_sdk else 'N/A'}"
        result.append(f"📱 sdkVersion: {sdk_text}")

        result.append("🔐 permissions:")
        if permissions:
            for p in permissions:
                result.append(f" - {p}")
        else:
            result.append("  (なし)")
        
        return "\n".join(result)

    def parse_xmltree_output(self, text: str) -> str:
        activities = []
        services = []
        receivers = []
        providers = []
        launcher = None

        lines = text.splitlines()
        total = len(lines)

        def extract_name(block):
            for line in block:
                l = line.lstrip()
                if "android:name" in l:
                    return l.split('"')[1]
            return None

        i = 0
        while i < total:
            line = lines[i].lstrip()

            # Activity
            if line.startswith("E: activity"):
                block = []
                j = i + 1
                while j < total and lines[j].lstrip().startswith("A:"):
                    block.append(lines[j])
                    j += 1
                name = extract_name(block)
                if name:
                    activities.append(name)
                i = j
                continue

            # Service
            if line.startswith("E: service"):
                block = []
                j = i + 1
                while j < total and lines[j].lstrip().startswith("A:"):
                    block.append(lines[j])
                    j += 1
                name = extract_name(block)
                if name:
                    services.append(name)
                i = j
                continue

            # Receiver
            if line.startswith("E: receiver"):
                block = []
                j = i + 1
                while j < total and lines[j].lstrip().startswith("A:"):
                    block.append(lines[j])
                    j += 1
                name = extract_name(block)
                if name:
                    receivers.append(name)
                i = j
                continue

            # Provider
            if line.startswith("E: provider"):
                block = []
                j = i + 1
                while j < total and lines[j].lstrip().startswith("A:"):
                    block.append(lines[j])
                    j += 1
                name = extract_name(block)
                if name:
                    providers.append(name)
                i = j
                continue

            # 起動アクティビティ
            if "android.intent.action.MAIN" in line:
                for k in range(i, -1, -1):
                    if lines[k].lstrip().startswith("E: activity"):
                        block = []
                        j = k + 1
                        while j < total and lines[j].lstrip().startswith("A:"):
                            block.append(lines[j])
                            j += 1
                        launcher = extract_name(block)
                        break

            i += 1

        result = []
        result.append("📂 Components")
        result.append(" - launchable-activity:")
        result.append(f"    • {launcher if launcher else '(なし)'}")
        result.append(" - activities:")
        result.extend([f"    • {a}" for a in activities]) if activities else result.append("    • (なし)")
        result.append(" - services:")
        result.extend([f"    • {s}" for s in services]) if services else result.append("    • (なし)")
        result.append(" - receivers:")
        result.extend([f"    • {r}" for r in receivers]) if receivers else result.append("    • (なし)")
        result.append(" - providers:")
        result.extend([f"    • {p}" for p in providers]) if providers else result.append("    • (なし)")

        return "\n".join(result)

    def run_analyze(self):
        aapt_path = Path(self.aapt_input.text())
        apk_path = Path(self.apk_input.text())

        if not aapt_path.exists() or not apk_path.exists():
            QMessageBox.warning(self, "パスエラー", "aaptまたはAPKファイルのパスが無効です")
            return
        
        try:
            result = subprocess.run(
                [str(aapt_path), "dump", "badging", str(apk_path)],
                capture_output=True,
                text=False,
                creationflags=subprocess.CREATE_NO_WINDOW if subprocess._mswindows else 0
            )
            # 必要な情報だけ取り出して整形
            raw_output = result.stdout.decode("utf-8") if result.returncode == 0 else result.stderr.decode("utf-8")
            formated = self.parse_aapt_output(raw_output)

            self.resultTextEdit.clear()
            self.resultTextEdit.append(formated)

            if self.detail_check.isChecked():
                result = subprocess.run(
                    [str(aapt_path), "dump", "xmltree", str(apk_path), "--file","AndroidManifest.xml"],
                    capture_output=True,
                    text=False,
                    creationflags=subprocess.CREATE_NO_WINDOW if subprocess._mswindows else 0
                )
                raw_output = result.stdout.decode("utf-8")
                formated = self.parse_xmltree_output(raw_output)
                self.resultTextEdit.append("\n" + formated)
        except Exception as e:
            QMessageBox.critical(self, "解析エラー", str(e))