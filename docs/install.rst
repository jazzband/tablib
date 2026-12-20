.. _install:

Installation
============

This part of the documentation covers the installation of Tablib. The first step to using any software package is getting it properly installed.


.. _installing:

-----------------
Installing Tablib
-----------------

Distribute & Pip
----------------

Of course, the recommended way to install Tablib is with `pip <https://pip.pypa.io>`_:

.. code-block:: console

    $ pip install tablib

You can also choose to install more dependencies to have more import/export
formats available:

.. code-block:: console

    $ pip install "tablib[xlsx]"

Or all possible formats:

.. code-block:: console

    $ pip install "tablib[all]"

which is equivalent to:

.. code-block:: console

    $ pip install "tablib[html, pandas, ods, xls, xlsx, yaml]"

-------------------
Download the Source
-------------------

To install Tablib from the current source checkout, clone the repository with
Git and install it with pip:

.. code-block:: console

    $ git clone https://github.com/jazzband/tablib.git
    $ cd tablib
    $ python -m pip install .

For information about contributing, see :ref:`Source Control <scm>`.


.. _updates:

Staying Updated
---------------

The latest version of Tablib will always be available here:

* PyPI: https://pypi.org/project/tablib/
* GitHub: https://github.com/jazzband/tablib/

When a new version is available, upgrading is simple::

    $ pip install tablib --upgrade


Now, go get a :ref:`Quick Start <quickstart>`.
