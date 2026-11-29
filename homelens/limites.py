"""Límite de exploraciones por usuario compartido por la instancia de la app."""

from collections import deque
from threading import Lock
from time import monotonic

_llamadas = {}
_candado = Lock()


def reservar_exploracion(user_id, limite: int) -> bool:
    ahora = monotonic()
    with _candado:
        for uid, tiempos in list(_llamadas.items()):
            while tiempos and tiempos[0] <= ahora - 60:
                tiempos.popleft()
            if not tiempos:
                del _llamadas[uid]
        tiempos = _llamadas.setdefault(user_id, deque())
        if limite <= 0 or len(tiempos) >= limite:
            return False
        tiempos.append(ahora)
        return True
