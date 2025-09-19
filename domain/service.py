from abc import ABC, abstractmethod

class CameraService(ABC):
    @abstractmethod
    def detect_presence(self) -> tuple[bool, float]:
        """Return (present, confidence)"""
        pass

  