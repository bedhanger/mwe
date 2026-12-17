pysubshell.ampersand
====================

Run a Python command in a subshell, asynchronously.

Example usage
-------------

.. code-block:: python

    from pysubshell.ampersand import Ampersand

    with Ampersand(print, 'Spam', 'Bacon', 'Eggs') as simple_function_call:
        print(f"{simple_function_call}: Schedule simple function call...")

        with Ampersand(exec, 'import this') as python_statement:
            print(f"{python_statement}: List important reminder...")

            with Ampersand(eval, 'print(42)') as compact_function_call:
                print(f"{compact_function_call}: Answer a question...")

See the ``main`` routine in `<https://gitlab.com/bedhanger/mwe/-/blob/master/python/pysubshell/src/pysubshell/ampersand/impl.py>`_
for more.

In the above, all statements will be run concurrently.

The different ways commands can be given to Python is catered for by the different invocations.

A simple way to do not much in the background is

.. code-block:: python

    with Ampersand(exec, 'from time import sleep; sleep(3)') as rest:
        print(f"{rest}: Not doing much...")

Installation
------------

.. code-block:: bash

    pip install pysubshell

.. code-block:: bash

    git clone https://gitlab.com/bedhanger/mwe.git
    cd mwe/python/pysubshell
    python -m venv --system-site-packages venv
    source venv/bin/activate
    python -m build
    python -m pip install .
    deactivate

It is recommended to carry out the build and install steps in a `venv
<https://docs.python.org/3/library/venv.html>`_.  This is shown in an exemplary manner in the
snipped above that deals with building from scratch.

The package is `on PyPI <https://pypi.org/project/pysubshell/>`_, so a ``pip-install``
should be sufficient.

The subshell
------------

We rely heavily on the provisions of `concurrent.futures
<https://docs.python.org/3/library/concurrent.futures.html>`_.

It is preferably a `new Python interpreter
<https://docs.python.org/3/library/concurrent.futures.html#interpreterpoolexecutor>`_;
failing that, a `new ProcessPoolExecutor
<https://docs.python.org/3/library/concurrent.futures.html#processpoolexecutor>`_;
failing that, a `new ThreadPoolExecutor
<https://docs.python.org/3/library/concurrent.futures.html#threadpoolexecutor>`_;
failing that, nothing and an error message that suggests that your Python installation is either too
old or broken.

Running the demo
----------------

.. code-block:: bash

    python -m pysubshell.ampersand
