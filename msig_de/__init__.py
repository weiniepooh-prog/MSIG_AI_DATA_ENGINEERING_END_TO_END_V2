"""msig_de — shared, importable library for the MSIG AI-Enabled Data Engineering training project.

Numbered stage folders (e.g. 04_Data_Engineering_Fundamentals) are not valid Python identifiers,
so all reusable logic lives here and stage scripts import it. Install once: `pip install -e .`
All data handled by this package is SYNTHETIC.
"""
__version__ = "2.0.0"

import os as _os

# Privacy by default: third-party libraries must not send usage telemetry from a governed environment.
_os.environ.setdefault("GX_ANALYTICS_ENABLED", "False")          # Great Expectations (PostHog)
_os.environ.setdefault("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")
