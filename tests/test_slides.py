import pytest
from gesture_slides.sessao import Session
from gesture_slides.arquivos import read_json


def test_demo():
    app = Session("dados/exemplo/sessao.jsonl")
    app.advance(3800)
    assert app.page == 2 and len(app.paths[2]) == 1
    app.advance(8000)
    assert app.summary() == read_json("dados/esperados/sessao.json")


def test_perfis():
    cfg = read_json("perfis/padroes.json")
    for keys in cfg["perfis"].values():
        sent = []
        app = Session(
            "dados/exemplo/sessao.jsonl",
            send=lambda delta: not sent.append(keys[0 if delta > 0 else 1]),
        )
        app.advance(8000)
        assert sent == [keys[0], keys[0], keys[1]]
    cfg["gestos"]["limpar"] = "palma"
    with pytest.raises(ValueError):
        Session(config=cfg)


def test_diagonal_e_foco():
    app = Session(send=lambda d: False)
    app.swipe(0, 0.2, 0.1)
    app.swipe(400, 0.8, 0.5)
    assert not app.stopped and app.page == 1
    app.change(1)
    assert app.stopped and app.page == 1
