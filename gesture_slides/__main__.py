import argparse
from pathlib import Path
from .arquivos import read_json, save_json
from .sessao import Session
from .calibracao import calibrate, load_profile
from .visual import save_media


def main():
    config = read_json("perfis/padroes.json")
    p = argparse.ArgumentParser(description="GestureSlides")
    p.add_argument("modo", choices=["demo", "apresentar", "perfis", "calibrar"])
    p.add_argument("--entrada", default="dados/exemplo/sessao.jsonl")
    p.add_argument("--saida", default="saida/sessao.json")
    p.add_argument("--perfil", choices=config["perfis"], default="interno")
    p.add_argument("--camera", type=int, default=0)
    for arg in ("midia", "enviar-teclas", "sem-janela"):
        p.add_argument("--" + arg, action="store_true")
    a = p.parse_args()
    if a.modo == "perfis":
        print(config)
        return
    if a.modo == "demo":
        session = Session(a.entrada)
        frames = []
        for t in (0, 500, 1100, 1500, 2000, 2700, 3700, 4500, 7500, 8000):
            session.advance(t)
            if a.midia:
                frames.append(session.render())
            if t == 2000:
                path = Path(a.saida).parent
                path.mkdir(parents=True, exist_ok=True)
                session.annotated(2).save(path / "anotacao-2.png")
        session.advance(float("inf"))
        if a.midia:
            save_media(frames, "docs", 4)
        save_json(a.saida, session.summary())
        print(session.summary())
        if not a.sem_janela:
            from .janela import display

            display("GestureSlides", Session(a.entrada))
        return
    from .camera import Camera

    path = "local/calibracao.json"
    if a.modo == "calibrar":
        calibrate(Camera(a.camera), path)
        return
    profile = load_profile(path)
    device = Camera(a.camera, profile["mao"])
    if a.enviar_teclas and a.perfil != "interno":
        from .externo import present

        present(device, config, profile, config["perfis"][a.perfil])
    else:
        from .janela import display

        display("GestureSlides", Session(None, config, profile), device)


if __name__ == "__main__":
    main()
