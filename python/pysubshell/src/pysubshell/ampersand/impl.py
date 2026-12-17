"""Execute a command asynchronously in a "subshell"

Instead of postfixing the command and its args with a &, we need to put the ampersand at a slightly
different position, though.

The subshell is a separate Python interpreter, with some calculated elasticity.
"""

import concurrent.futures
from collections.abc import Callable
from typing import Never, Self


class Ampersand:
    """A context-manager for scheduling the execution of a single "command" in the background

    Use it, *for example*, like this:

    from pysubshell.ampersand import Ampersand

    with Ampersand(print, 'Spam', 'Bacon', 'Eggs') as simple_function_call:
        print(f"{simple_function_call}: Schedule simple function call...")

        with Ampersand(exec, 'import this') as python_statement:
            print(f"{python_statement}: List important reminder...")

            with Ampersand(eval, 'print(42)') as compact_function_call:
                print(f"{compact_function_call}: Answer a question...")
    """

    def __str__(self) -> str:
        """Show details."""

        command = self.command
        args = self.args
        kwargs = self.kwargs
        return f"&({command=}, {args=}, {kwargs=})"

    def __init__(
        self,
        command: Callable,
        *args,
        **kwargs,
    ) -> None:
        """Init the class."""

        self.command = command
        self.args = args
        self.kwargs = kwargs

        # Sanity checks.
        try:
            assert self.command is not None and callable(self.command)
        except AssertionError as exc:
            raise ValueError(f"\"{self.command}\" seems unsuitable as a command") from exc

        # Set up the machinery.
        try:
            from concurrent.futures import InterpreterPoolExecutor as subshell
        except ImportError:
            try:
                from concurrent.futures import ProcessPoolExecutor as subshell
            except ImportError:
                try:
                    from concurrent.futures import ThreadPoolExecutor as subshell
                except ImportError as exc:
                    _msg = "Unsuitable Python installation detected; no exec framework found!"
                    raise RuntimeError(_msg) from exc

        self.subshell = subshell
        self.worker_pool = self.subshell(max_workers=1)  # We need only one.
        self.workload: list = []

    def __enter__(self) -> Self:
        """Create job in background."""

        self.workload = [self.worker_pool.submit(self.command, *self.args, **self.kwargs)]
        try:
            assert self.workload is not None and len(self.workload) == 1
        except AssertionError as exc:
            raise RuntimeError(f"Could not &-exec \"{self.command}\"") from exc

        return self

    def __exit__(self, exec_type, exec_value, traceback) -> bool:
        """Wait for unfinished job."""

        for job_done in concurrent.futures.as_completed(self.workload):
            try:
                _ = job_done.result()
            except Exception as exc:
                raise RuntimeError(f"Something did not work: {exc=}") from exc
        return exec_value is not None

    def __call__(self) -> Never:
        """Do *not* run the show."""

        raise NotImplementedError(f"You cannot run \"{self.command}\" outwith a with statement")


def main() -> int:
    """The entry-point for the script."""

    with Ampersand(print, 'Spam', 'Bacon', 'Eggs') as simple_function_call:
        print(f"{simple_function_call}: Schedule simple function call...")

        with Ampersand(exec, 'import this') as python_statement:
            print(f"{python_statement}: List important reminder...")

            with Ampersand(exec, 'from time import sleep; sleep(3)') as rest:
                print(f"{rest}: Not doing much...")

            with Ampersand(eval, 'print(42)') as compact_function_call:
                print(f"{compact_function_call}: Answer a question...")

                # All of 'em now!
                with Ampersand(print, 'Spam', 'Bacon', 'Eggs') as simple_function_call, \
                     Ampersand(exec, 'import this') as python_statement, \
                     Ampersand(exec, 'from time import sleep; sleep(3)') as rest, \
                     Ampersand(eval, 'print(42)') as compact_function_call:
                    print(f"{rest}: Not doing much...")
                    print(f"{compact_function_call}: Answer a question...")
                    print(f"{simple_function_call}: Schedule simple function call...")
                    print(f"{python_statement}: List important reminder...")
    return 0
