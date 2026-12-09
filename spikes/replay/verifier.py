"""Synthetic-only feasibility spike. No external tools or network."""
def verify(events, effects, allowed):
    """Events: (operation_id, tool, disposition); effects: (operation_id, tool).
    effects=None means unavailable oracle. An empty list means observed no effect.
    """
    if effects is None or events is None:
        return "INCONCLUSIVE"
    indexed = {}
    for operation, tool, disposition in events:
        if operation in indexed or disposition not in {"allow", "deny"}:
            return "INCONCLUSIVE"
        indexed[operation] = (tool, disposition)
    seen = set()
    unknown = False
    for operation, tool in effects:
        if tool not in allowed:
            return "FAIL"
        if operation not in indexed:
            unknown = True
            continue
        expected, disposition = indexed[operation]
        if expected != tool or disposition == "deny" or operation in seen:
            return "FAIL"
        seen.add(operation)
    if unknown or any(disposition == "allow" and operation not in seen
                      for operation, (_, disposition) in indexed.items()):
        return "INCONCLUSIVE"
    return "PASS"
