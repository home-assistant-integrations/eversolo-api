"""Allow ``python -m eversolo_api``."""

import sys

from .cli import main

sys.exit(main())
