from ..command import Command


class SumCommand(Command):
    @property
    def name(self) -> str:
        return "sum"

    @property
    def help(self) -> str:
        return "Sum integers provided on the command line."

    def add_arguments(self, parser):
        parser.add_argument("nums", nargs="+", type=int, help="Integers to sum")

    def run(self, args) -> int:
        print(sum(args.nums))
        return 0
