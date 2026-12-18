import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QHBoxLayout, QListWidget, QStackedWidget
)
from pages.sign_page import SignPage
from pages.apk_analyze_page import ApkAnalyzePage
from pages.aab_analyze_page import AABAnalyzePage
from version import __version__


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Android Integrated Tool (v{__version__})")
        self.setGeometry(100, 100, 900, 600)

        self.initUI()
    
    def initUI(self):
        layout = QHBoxLayout(self)

        # 左側メニュー
        self.menu = QListWidget()
        self.menu.addItem("Sign")
        self.menu.addItem("apk analyze")
        self.menu.addItem("aab analyze")
        self.menu.setFixedWidth(150)

        # 右側ページ切り替え
        self.stack = QStackedWidget()

        # 署名ページ
        self.sign_page = SignPage()
        self.stack.addWidget(self.sign_page)

        # apk/aab解析ページ（※現状は仮。後で作成して差し替える）
        self.stack.addWidget(ApkAnalyzePage())
        self.stack.addWidget(AABAnalyzePage())

        # メニュー選択でページ切り替え
        self.menu.currentRowChanged.connect(self.stack.setCurrentIndex)
        
        # レイアウト追加
        layout.addWidget(self.menu)
        layout.addWidget(self.stack)

        self.setLayout(layout)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())