from statistics import median
from pathlib import Path
from .arquivos import save_json, read_json


def map_point(obs, profile):
    if not obs.get("presente", True) or "x" not in obs:
        return obs
    point = dict(obs)
    for axis in ("x", "y"):
        a, b = profile[axis]
        if abs(b - a) < 0.05:
            raise ValueError("Área calibrada muito pequena. Calibre novamente.")
        value = (obs[axis] - a) / (b - a)
        point[axis] = min(1, max(0, value))
    return point


def calibrate(camera, filename):
    cv2 = camera.cv2
    corners = []
    try:
        for label in [
            "Superior esquerdo",
            "Superior direito",
            "Inferior direito",
            "Inferior esquerdo",
        ]:
            samples = []
            while True:
                obs, rgb = camera.read()
                view = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
                if obs.get("presente"):
                    samples.append((obs["x"], obs["y"]))
                    samples = samples[-10:]
                    x, y = samples[-1]
                    cv2.circle(
                        view,
                        (int(x * view.shape[1]), int(y * view.shape[0])),
                        8,
                        (0, 255, 255),
                        -1,
                    )
                else:
                    samples.clear()
                message = f"{label}  {len(samples)}/10 | Espaco: fixar | Esc: sair"
                cv2.putText(
                    view,
                    message,
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.52,
                    (0, 255, 255),
                    2,
                )
                cv2.imshow("Calibracao", view)
                key = cv2.waitKey(10) & 255
                if key == 27:
                    return
                if key == 32 and len(samples) == 10:
                    corners.append([median(values) for values in zip(*samples)])
                    break
        a, b, c, d = corners
        profile = {
            "x": [(a[0] + d[0]) / 2, (b[0] + c[0]) / 2],
            "y": [(a[1] + b[1]) / 2, (c[1] + d[1]) / 2],
            "mao": camera.side,
        }
        map_point({"x": 0.5, "y": 0.5}, profile)
        save_json(filename, profile)
        print("Perfil salvo em", filename)
    finally:
        camera.close()
        cv2.destroyAllWindows()


def load_profile(filename):
    if Path(filename).is_file():
        return read_json(filename)
    return {"x": [0, 1], "y": [0, 1], "mao": "qualquer"}
