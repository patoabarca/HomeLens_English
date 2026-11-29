"""Límites por usuario y actividad compartidos por la instancia de la app."""

from collections import deque
from threading import Lock
from time import monotonic

_llamadas = {}
_candado = Lock()


def reservar_operacion(user_id, actividad: str, limite: int) -> bool:
    with _candado:
        ahora = monotonic()
        for uid, tiempos in list(_llamadas.items()):
            while tiempos and tiempos[0] <= ahora - 60:
                tiempos.popleft()
            if not tiempos:
                del _llamadas[uid]
        clave = (user_id, actividad)
        tiempos = _llamadas.get(clave)
        if limite <= 0 or (tiempos is not None and len(tiempos) >= limite):
            return False
        if tiempos is None:
            tiempos = _llamadas[clave] = deque()
        tiempos.append(ahora)
        return True


def reservar_exploracion(user_id, limite: int) -> bool:
    return reservar_operacion(user_id, "exploraciones", limite)
