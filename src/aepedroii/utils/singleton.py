from threading import Lock
from typing import Any


class SingletonMeta(type):
    """Metaclass para implementar o padrão Singleton."""

    _instances = {}

    # A lock para garantir que a criação da instância seja thread-safe.
    _lock: Lock = Lock()

    def __call__(cls, *args, **kwargs) -> Any:
        """Controla a criação da instância Singleton."""

        with cls._lock:
            if cls not in cls._instances:
                instance = super().__call__(*args, **kwargs)
                cls._instances[cls] = instance

        return cls._instances[cls]
