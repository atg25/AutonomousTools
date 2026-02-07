from ..command import Command


class HelloCommand(Command):
    @property
    def name(self) -> str:
        return "hello"

    @property
    def help(self) -> str:
        return "Print a friendly greeting."

    def add_arguments(self, parser):
        parser.add_argument("--name", "-n", default="World", help="Name to greet")

    def run(self, args) -> int:
        print(f"Hello, {args.name}!")
        return 0
