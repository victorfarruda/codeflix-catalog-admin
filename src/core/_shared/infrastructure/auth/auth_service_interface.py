from abc import ABC, abstractmethod


class AuthServiceInterface(ABC):

    @abstractmethod
    def has_role(self, role: str) -> bool:
        pass

    @abstractmethod
    def is_authenticated(self) -> bool:
        pass
