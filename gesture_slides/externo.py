"""Sobreposição de apresentação para o monitor principal no Windows."""

import ctypes
from time import monotonic
from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import QPainter, QPen, QColor
from PySide6.QtWidgets import QApplication, QWidget, QMessageBox
from .sessao import Session


class Overlay(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.WindowTransparentForInput
            | Qt.WindowDoesNotAcceptFocus
        )

    def paintEvent(self, event):
        p = QPainter(self)
        s = self.session
        p.setPen(QPen(QColor("#de3549"), 5))
        for line in s.paths[s.page]:
            points = [QPointF(x * self.width(), y * self.height()) for x, y in line]
            for a, b in zip(points, points[1:]):
                p.drawLine(a, b)
        if s.pointer_pos:
            x, y = s.pointer_pos
            p.drawEllipse(QPointF(x * self.width(), y * self.height()), 12, 12)
        p.drawText(
            20,
            35,
            f"Página {s.page}  |  {s.elapsed // 1000}s  |  F8 sair  |  F9 pausa  |  F6/F7 ajustar",
        )
        p.end()


def present(camera, config, profile, keys):
    import pyautogui

    user = ctypes.windll.user32
    app = QApplication([])
    if (
        QMessageBox.question(
            None,
            "Apresentação",
            "Enviar teclas? Ative os slides nos próximos 5 segundos.",
        )
        != QMessageBox.Yes
    ):
        camera.close()
        return
    start = monotonic() + 5
    win_id = None

    def send(delta):
        if user.GetForegroundWindow() != win_id:
            return False
        pyautogui.press(keys[0 if delta > 0 else 1])
        return True

    session = Session(None, config, profile, send)
    window = Overlay(session)
    timer = QTimer()
    pressed = set()

    def tick():
        nonlocal win_id
        if user.GetAsyncKeyState(0x77) & 0x8000:
            app.quit()
            return
        if monotonic() < start:
            return
        if win_id is None:
            win_id = user.GetForegroundWindow()
            window.showFullScreen()
        if user.GetForegroundWindow() != win_id:
            session.stopped = True
        down = {k for k in (0x75, 0x76, 0x78) if user.GetAsyncKeyState(k) & 0x8000}
        for key in down - pressed:
            if key == 0x78:
                session.pause()
            else:
                n = max(1, session.page + (1 if key == 0x76 else -1))
                session.route.append(n)
                session.paths.setdefault(n, [])
        pressed.clear()
        pressed.update(down)
        try:
            data, _ = camera.read()
            session.observe(int((monotonic() - start) * 1000), data)
            window.update()
        except Exception as exc:
            print(exc)
            app.quit()

    timer.timeout.connect(tick)
    timer.start(40)
    try:
        app.exec()
    finally:
        camera.close()
