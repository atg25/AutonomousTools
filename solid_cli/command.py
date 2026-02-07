from abc import ABC, abstractmethod
from argparse import ArgumentParser


class Command(ABC):
    """Abstract command interface following SOLID principles.

    - Single Responsibility: a command only describes its arguments and how to run.
    - Open/Closed: new commands can be added without modifying the framework.
    - Dependency Inversion: commands depend on abstractions (this interface).
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Subcommand name (e.g. 'hello')."""

    @property
    def help(self) -> str:
        return ""

    @abstractmethod
    def add_arguments(self, parser: ArgumentParser) -> None:
        """Attach argparse arguments for this command."""

    @abstractmethod
    def run(self, args) -> int:
        """Execute the command. Return exit code (int)."""
