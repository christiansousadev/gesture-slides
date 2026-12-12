from collections import deque
from PIL import Image, ImageDraw
from .replay import Timeline
from .visual import frame, box, text, cursor, INK, MUTED, MINT, WHITE, BLUE, TEAL, LINE
from .arquivos import read_json
from .calibracao import map_point

TITLES = (
    "O saldo não fecha",
    "Onde está a diferença?",
    "Registrar o ajuste",
    "Fechamento aprovado",
)


def slide(number):
    image = Image.new("RGB", (900, 500), WHITE)
    d = ImageDraw.Draw(image)
    text(d, 46, 42, "FINANÇAS    /    CONCILIAÇÃO", 17, TEAL, True)
    text(d, 46, 96, TITLES[number - 1], 42, INK, True)
    labels = [
        [("Razão", 1500), ("Extrato", 1480)],
        [("Valor esperado", 520), ("Pagamento", 500), ("Diferença", 20)],
        [("Pagamento", 500), ("Complemento", 20), ("Valor corrigido", 520)],
        [("Razão", 1480), ("Extrato", 1480)],
    ][number - 1]
    limit = max(v for _, v in labels)
    for i, (name, value) in enumerate(labels):
        y = 194 + 80 * i
        text(d, 46, y + 14, name, 19, INK, True, "lm")
        box(d, (256, y, 692, y + 28), "#edf2f8", 12)
        box(
            d,
            (256, y, 256 + int(436 * value / limit), y + 28),
            TEAL if value != 20 else "#fdab65",
            8,
        )
        text(
            d, 730, y + 14, "R$ " + f"{value:,}".replace(",", "."), 23, BLUE, True, "lm"
        )
    text(d, 46, 456, "Abril de 2025   •   Dados fictícios", 17, MUTED)
    text(d, 842, 456, f"{number} / 4", 17, MUTED, True, "rt")
    return image


class Session(Timeline):
    def __init__(self, source=None, config=None, profile=None, send=None):
        self.config = config or read_json("perfis/padroes.json")
        self.gestures = self.config["gestos"]
        if len(set(self.gestures.values())) != 4:
            raise ValueError("Escolha poses distintas nos quatro modos.")
        self.profile = profile
        self.send = send
        self.pages = [slide(i) for i in range(1, 5)]
        super().__init__(source)

    def reset(self):
        self.route = [1]
        self.paths = {i: [] for i in range(1, 5)}
        self.now = self.elapsed = self.drawn = self.cleared = 0
        self.stopped = False
        self.rearmed = True
        self.trail = deque()
        self.ready = self.fist = self.pointer_pos = self.drawing = None
        self.cleaned = False
        self.status = "Pronto"

    @property
    def page(self):
        return self.route[-1]

    def change(self, delta):
        target = self.page + delta
        if target < 1 or (not self.send and target > 4):
            return
        if self.send and not self.send(delta):
            self.stopped = True
            return
        self.paths.setdefault(target, [])
        self.route.append(target)
        self.status = "Avançar" if delta > 0 else "Voltar"
        self.drawing = None

    def clear(self):
        self.paths[self.page].clear()
        self.cleared += 1
        self.status = "Página limpa"

    def pause(self):
        self.stopped = not self.stopped
        self.trail.clear()
        self.drawing = self.fist = self.pointer_pos = None

    def controls(self):
        return [
            ("Voltar", lambda: self.change(-1)),
            ("Avançar", lambda: self.change(1)),
            ("Limpar", self.clear),
            ("Pausar / retomar", self.pause),
        ]

    def observe(self, t, obs):
        if not self.stopped:
            self.elapsed += max(0, t - self.now)
        self.now = t
        if "controle" in obs:
            if (
                obs["controle"] == "pausar"
                and not self.stopped
                or obs["controle"] == "retomar"
                and self.stopped
            ):
                self.pause()
            return
        if self.stopped:
            return
        obs = map_point(obs, self.profile) if self.profile else obs
        pose = obs["pose"]
        x, y = obs.get("x", 0), obs.get("y", 0)
        self.pointer_pos = None
        if pose != self.gestures["desenhar"]:
            self.drawing = None
        if pose != self.gestures["navegar"]:
            self.trail.clear()
            self.ready = None
        if pose != self.gestures["limpar"]:
            self.fist = None
            self.cleaned = False
        if pose == self.gestures["navegar"]:
            self.swipe(t, x, y)
        elif pose == self.gestures["limpar"]:
            if self.fist is None:
                self.fist = t
            if t - self.fist >= 800 and not self.cleaned:
                self.clear()
                self.cleaned = True
        elif pose in (self.gestures["desenhar"], self.gestures["apontar"]):
            self.pointer_pos = x, y
            if pose == self.gestures["desenhar"]:
                if self.drawing is None:
                    self.drawing = []
                    self.paths[self.page].append(self.drawing)
                    self.drawn += 1
                self.drawing.append((x, y))
                self.status = "Anotando"
            else:
                self.status = "Ponteiro"

    def swipe(self, t, x, y):
        if not self.rearmed:
            if 0.4 <= x <= 0.6:
                if self.ready is None:
                    self.ready = t
                if t - self.ready >= self.config["repouso_ms"]:
                    self.rearmed = True
                    self.trail.clear()
            else:
                self.ready = None
            return
        self.trail.append((t, x, y))
        while self.trail and t - self.trail[0][0] > 500:
            self.trail.popleft()
        dx = x - self.trail[0][1]
        if (
            abs(dx) >= self.config["deslocamento"]
            and max(abs(y - p[2]) for p in self.trail) <= 0.12
        ):
            self.change(1 if dx > 0 else -1)
            self.rearmed = False
            self.ready = None

    def annotated(self, n):
        img = self.pages[(n - 1) % 4].copy()
        d = ImageDraw.Draw(img)
        for path in self.paths[n]:
            data = [(x * 900, y * 500) for x, y in path]
            if len(data) > 1:
                d.line(data, fill="#e43449", width=5)
        return img

    def summary(self):
        return dict(
            paginas=self.route,
            tracos=self.drawn,
            limpezas=self.cleared,
            tempo_ativo_ms=self.elapsed,
            visiveis=len(self.paths[self.page]),
        )

    def hint(self):
        return "Palma: trocar slide    •    Indicador: apontar    •    Pinça: desenhar    •    Punho: limpar"

    def render(self):
        img, d = frame(
            "GestureSlides",
            "Conciliação contábil",
            "Pausado" if self.stopped else self.status,
            not self.stopped,
        )
        box(d, (24, 108, 946, 630), WHITE, edge=LINE)
        img.paste(self.annotated(self.page), (35, 119))
        if self.pointer_pos:
            x, y = self.pointer_pos
            cursor(d, 35 + x * 900, 119 + y * 500)
        for n in range(1, 5):
            y = 110 + (n - 1) * 131
            box(d, (963, y, 1092, y + 112), MINT if n == self.page else WHITE)
            text(
                d,
                1027,
                y + 55,
                str(n),
                30,
                TEAL if n == self.page else MUTED,
                True,
                "mm",
            )
        text(
            d,
            36,
            650,
            f"Tempo ativo   {self.elapsed // 60000:02d}:{self.elapsed // 1000 % 60:02d}",
            19,
            INK,
            True,
        )
        text(
            d,
            1068,
            650,
            "Controle armado" if self.rearmed else "Retorne a mão ao centro",
            18,
            TEAL,
            True,
            "rt",
        )
        return img
