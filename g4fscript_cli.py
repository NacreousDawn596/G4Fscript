#!/usr/bin/env python3
"""
Entry point for g4fscript CLI executable builds
This file is used as the main entry point for building executables with Nuitka
"""

import g4fscript.debug
g4fscript.debug.enable_logging()

import g4fscript.cli

if __name__ == "__main__":
    g4fscript.cli.main()