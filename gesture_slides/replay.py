from .arquivos import observations


class Timeline:
    """Use the timestamps of the recorded samples even when rendering slowly."""

    def __init__(self, source):
        self.source = source
        self.restart()

    def restart(self):
        self.stream = iter(observations(self.source)) if self.source else iter(())
        self.next = next(self.stream, None)
        self.reset()

    def advance(self, elapsed):
        while self.next and self.next["t_ms"] <= elapsed:
            item = self.next
            self.next = next(self.stream, None)
            self.observe(item["t_ms"], item)
        return self.next is not None

    def controls(self):
        return []

    def stop(self):
        pass
