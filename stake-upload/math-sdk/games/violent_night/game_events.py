"""VIOLENT NIGHT book-event helpers.

Event names and payloads remain provisional until mapped to pinned Web SDK
book-event types and handlers.
"""


def add_bonus_multiplier_event(gamestate, multiplier: int) -> None:
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": "violentNightBonusMultiplier",
        "multiplier": multiplier,
    })
