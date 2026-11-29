#!/usr/bin/env python3
"""Flatten a Superset chart definition into a review record.

Offline pattern from the ZQM Computing cookbook series. Uses bundled sample
data only: no credentials, network calls, or upstream tool binaries.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any

SAMPLE: Any = {"viz_type":"bar","datasource":"events","metrics":["count"]}


def pattern(data: Any) -> dict:
    """Return a flat, JSON-serializable record from the sample input."""
    metrics = data.get("metrics", [])
    return {"type": data.get("viz_type", ""), "datasource": data.get("datasource", ""), "metrics": metrics, "field_count": len(metrics)}


if __name__ == "__main__":
    print(json.dumps(pattern(SAMPLE), indent=2, sort_keys=True))
