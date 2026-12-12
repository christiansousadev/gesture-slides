"""Qt adapter. Importing a project never opens a window or a camera."""

from time import monotonic
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QPixmap, QImage, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QMessageBox,
)


def display(title, app, camera=None, live=False):
    qt = QApplication.instance() or QApplication([])
    window = QMainWindow()
    window.setWindowTitle(title)
    window.setStyleSheet("""
        QWidget {background:#f0f4f6; color:#172e3b; font:15px 'Segoe UI'}
        QPushButton {background:white; border:1px solid #bad0dc; border-radius:8px; padding:7px 14px}
        QPushButton:hover, QPushButton:focus {background:#cdf6e8}
    """)
    central = QWidget()
    layout = QVBoxLayout(central)
    window.setCentralWidget(central)
    toolbar = QHBoxLayout()
    layout.addLayout(toolbar)
    view = QLabel()
    view.setAlignment(Qt.AlignmentFlag.AlignCenter)
    view.setMinimumSize(560, 350)
    view.setSizePolicy(
        view.sizePolicy().Policy.Ignored, view.sizePolicy().Policy.Ignored
    )
    layout.addWidget(view, 1)
    status = QLabel()
    layout.addWidget(status)
    window.resize(1140, 820)
    timer = QTimer()
    start = monotonic()
    active = True

    def refresh():
        img = app.render()
        pixels = img.convert("RGB").tobytes()
        frame = QImage(
            pixels, img.width, img.height, img.width * 3, QImage.Format.Format_RGB888
        )
        pixmap = QPixmap.fromImage(frame)
        view.setPixmap(
            pixmap.scaled(
                view.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        status.setText(app.hint())

    def tick():
        nonlocal active
        try:
            elapsed = int((monotonic() - start) * 1000)
            if camera:
                obs, _ = camera.read()
                app.observe(elapsed, obs)
            elif active:
                active = app.advance(elapsed)
            refresh()
        except Exception as exc:
            timer.stop()
            app.stop()
            QMessageBox.warning(window, title, str(exc))
            window.close()

    def button(label, callback):
        b = QPushButton(label)
        b.clicked.connect(lambda: callback())
        toolbar.addWidget(b)

    def toggle():
        nonlocal start, active
        app.restart()
        start = monotonic()
        active = True

    if (
        live
        and QMessageBox.question(
            window, title, "Permitir controle do computador nesta sessão?"
        )
        != QMessageBox.Yes
    ):
        if camera:
            camera.close()
        return
    toolbar.addWidget(
        QLabel(
            "Controle do sistema"
            if live
            else ("Câmera · prévia" if camera else "Demonstração local")
        )
    )
    toolbar.addStretch()
    if not camera:
        button("Reiniciar", toggle)
    for label, action in app.controls():
        button(label, action)
    button("Sair  ·  Esc", window.close)
    QShortcut(QKeySequence("Escape"), window, activated=window.close)
    if hasattr(app, "pointer"):

        def send(event, kind):
            area = view.pixmap()
            if not area or not area.width():
                return
            x = (
                event.position().x() - (view.width() - area.width()) / 2
            ) / area.width()
            y = (
                event.position().y() - (view.height() - area.height()) / 2
            ) / area.height()
            app.pointer(round(x * 1120), round(y * 700), kind)

        view.mousePressEvent = lambda e: send(e, "press")
        view.mouseMoveEvent = lambda e: send(e, "move")
        view.mouseReleaseEvent = lambda e: send(e, "release")
    window.show()
    timer.timeout.connect(tick)
    timer.start(40)
    try:
        qt.exec()
    finally:
        timer.stop()
        app.stop()
        if camera:
            camera.close()
