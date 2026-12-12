import json
from pathlib import Path


def read_json(filename):
    return json.loads(Path(filename).read_text(encoding="utf-8"))


def save_json(filename, value):
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def observations(filename):
    last = -1
    with Path(filename).open(encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            try:
                item = json.loads(line)
                if not isinstance(item["t_ms"], int) or item["t_ms"] <= last:
                    raise ValueError("t_ms precisa ser inteiro crescente")
                last = item["t_ms"]
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"Linha {number}: {exc}") from exc
            yield item
