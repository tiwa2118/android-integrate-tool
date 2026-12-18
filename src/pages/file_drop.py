from pathlib import Path
from PyQt5.QtWidgets import QLineEdit, QTextEdit


class FileDropMixin:
    """
    ページ全体でファイルのD&Dを受け付け、拡張子で入力欄に振り分ける
    """
    def setup_file_drop(self, routes: dict):
        # 拡張子は小文字に揃えて保持
        self._drop_routes = {ext.lower(): w for ext, w in routes.items()}
        self.setAcceptDrops(True)

        # 子ウィジェットがドロップを先に受け取らないようにする
        # (※QlineEditは file:///... の文字列を入れてしまうため)
        for w in self.findChildren(QLineEdit):
            w.setAcceptDrops(False)
        for w in self.findChildren(QTextEdit):
            w.setAcceptDrops(False)
            w.viewport().setAcceptDrops(False)

    def _routable_files(self, mime):
        """
        ドロップされたURLのうち、振り分け先があるファイルだけを返す
        """
        if not mime.hasUrls():
            return []
        files = []
        for url in mime.urls():
            if not url.isLocalFile():
                continue
            local = url.toLocalFile()
            path = Path(local)
            widget = self._drop_routes.get(path.suffix.lower())
            if widget is not None and path.is_file():
                files.append((local, widget))
        return files

    def dragEnterEvent(self, event):
        if self._routable_files(event.mimeData()):
            event.acceptProposedAction()
        else:
            event.ignore()  # 対象外のファイルは禁止カーソルになる

    def dropEvent(self, event):
        files = self._routable_files(event.mimeData())
        if not files:
            event.ignore()
            return
        for local, widget in files:
            widget.setText(local)
            self.on_file_dropped(local, widget)
        event.acceptProposedAction()

    def on_file_dropped(self, path: str, widget):
        """
        ドロップ後に追加の処理をしたいページはこれを上書きする
        """
        pass