"""Run before going on stage: python scripts/preflight.py [--offline]. Exit code 0 = ready."""
import sys

from auditlab.live.preflight import main

sys.exit(main())
