"""VIOLENT NIGHT event helpers.

Event names/payloads must be reconciled with the final Web SDK event contract
before client integration and Studio submission.
"""
def add_chaser_collection_event(gamestate, collected: int, total: int) -> None:
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": "violentNightChaser",
        "collected": collected,
        "total": total,
    })


def add_bonus_multiplier_event(gamestate, multiplier: int) -> None:
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": "violentNightBonusMultiplier",
        "multiplier": multiplier,
    })
