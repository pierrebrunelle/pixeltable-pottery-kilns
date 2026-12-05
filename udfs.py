"""UDFs for the kiln log (pure Python, no table imports)."""

import pixeltable as pxt

# Orton cones: 0x cones are written as negative numbers (cone 06 -> -6).
MID_FIRE_MAX = 7


@pxt.udf
def cone_band(target_cone: int) -> str:
    """Classify an Orton cone number as low-, mid- or high-fire."""
    if target_cone < 0:
        return 'low-fire'
    if target_cone <= MID_FIRE_MAX:
        return 'mid-fire'
    return 'high-fire'
