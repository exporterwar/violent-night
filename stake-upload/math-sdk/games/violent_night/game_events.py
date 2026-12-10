"""VIOLENT NIGHT book-event helpers.

Only emit event types understood by the pinned Web SDK. The global multiplier
event is emitted once per winning connection so the UI can replay progression.
"""
def update_global_multiplier_event(gamestate, multiplier: int) -> None:
    """Emit the pinned Web SDK updateGlobalMult event."""
    multiplier = int(multiplier)
    if multiplier < 1:
        raise ValueError("global multiplier must be >= 1")
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": "updateGlobalMult",
        "globalMult": multiplier,
    })
