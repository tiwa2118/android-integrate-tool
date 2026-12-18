from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QFileDialog,
    QLabel, QLineEdit, QMessageBox, QTextEdit
)
from pathlib import Path

from signer import sign_file, verify_signature
from config import load_tool_path
from pages.file_drop import FileDropMixin

class SignPage(FileDropMixin, QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.setup_file_drop({
            ".jks": self.keystore_input,
            ".keystore": self.keystore_input,
            ".apk": self.file_input,
            ".aab": self.file_input
        })

    def initUI(self):
        layout = QVBoxLayout()
        # keystore入力
        self.keystore_input = QLineEdit()
        layout.addWidget(QLabel('Keystore Path:'))
        layout.addWidget(self.keystore_input)

        self.btn_select_keystore = QPushButton('Select Keystore', self)
        self.btn_select_keystore.clicked.connect(self.select_keystore)
        layout.addWidget(self.btn_select_keystore)

        # パスワード入力
        self.keystore_password_input = QLineEdit()
        self.keystore_password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(QLabel('Keystore Password:'))
        layout.addWidget(self.keystore_password_input)

        # エイリアス入力
        self.key_alias_input = QLineEdit()
        layout.addWidget(QLabel('Key Alias'))
        layout.addWidget(self.key_alias_input)

        # ファイル入力
        self.file_input = QLineEdit()
        layout.addWidget(QLabel('APK/AAB File Path:'))
        layout.addWidget(self.file_input)

        # ファイル選択ボタン
        btn_select_file = QPushButton('Select File')
        btn_select_file.clicked.connect(self.select_file)
        layout.addWidget(btn_select_file)

        # 実行ボタン
        btn_sign = QPushButton('Sign File')
        btn_sign.clicked.connect(self.run_signing)
        layout.addWidget(btn_sign)

        btn_verify = QPushButton('Verify Signature')
        btn_verify.clicked.connect(self.run_verification)
        layout.addWidget(btn_verify)
        
        # 署名解析結果
        self.resultTextEdit = QTextEdit()
        self.resultTextEdit.setReadOnly(True)
        layout.addWidget(QLabel('File signature information:'))
        layout.addWidget(self.resultTextEdit)

        self.setLayout(layout)

    def select_keystore(self):
        options = QFileDialog.Options()
        file, _ = QFileDialog.getOpenFileName(self, "Select Keystore File", "",
                                              "Keystore Files (*.jks *.keystore);;All Files (*)", options=options)
        if file:
            self.keystore_input.setText(file)

    def select_file(self):
        options = QFileDialog.Options()
        file, _ = QFileDialog.getOpenFileName(self, "Select APK/AAB File", "",
                                              "APK/AAB Files (*.apk *.aab);;All Files (*)", options=options)
        if file:
            self.file_input.setText(file)
    
    def run_signing(self):
        keystore = Path(self.keystore_input.text())
        password = self.keystore_password_input.text()
        alias = self.key_alias_input.text()
        target_file = Path(self.file_input.text())

        result = sign_file(keystore, password, alias, target_file)

        if result.startswith("[署名エラー]") or result.startswith("[実行エラー]"):
            QMessageBox.critical(self, "署名失敗", result)
        else:
            QMessageBox.information(self, "署名成功", "署名が正常に付与されました。")
    
    def run_verification(self):
        target_file = Path(self.file_input.text())
        if not target_file.exists():
            QMessageBox.warning(self, "ファイル未検出", "指定されたファイルが存在しません")
            return
        
        tool_paths = {
            "apksigner": load_tool_path("apksignerJarPath"),
            "keytool": load_tool_path("keytoolPath")
        }

        result = verify_signature(tool_paths, target_file)
        self.resultTextEdit.clear()
        self.resultTextEdit.append(result)