"""Lets you run the tests against the reference solutions:

    Mac/Linux:   USE_SOLUTIONS=1 pytest
    PowerShell:  $env:USE_SOLUTIONS=1; pytest; Remove-Item Env:USE_SOLUTIONS
"""

import os
import sys
from pathlib import Path

if os.environ.get("USE_SOLUTIONS"):
    sys.path.insert(0, str(Path(__file__).parent / "solutions"))
