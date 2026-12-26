"""Offline check of the strategy fallback: python check_strategy.py"""
from agents import normalize_strategy

STOCK = {
    "Obsidian Trench": {"item_name": "Obsidian Trench", "stock_qty": 120, "wholesale_price_eur": 850.0},
    "Noir Midi Dress": {"item_name": "Noir Midi Dress", "stock_qty": 200, "wholesale_price_eur": 480.0},
    "Ivory Blazer": {"item_name": "Ivory Blazer", "stock_qty": 0, "wholesale_price_eur": 620.0},
}
find = STOCK.get
trench = {"item_found": True, "item_name": "Obsidian Trench"}
asked = {"quantity": 150, "price": 1200}


def run(strategy, extracted=asked, report=trench):
    s = normalize_strategy(extracted, report, strategy, find=find)
    assert isinstance(s["suggested_quantity"], int) and isinstance(s["suggested_price"], (int, float))
    return s


# the three crashes seen live: None quantity / price
s = run({"action": "ALTERNATIVE", "alternative_item": "Noir Midi Dress", "suggested_quantity": None, "suggested_price": None})
assert (s["suggested_quantity"], s["suggested_price"]) == (150, 1200)
s = run({"action": "ALTERNATIVE", "alternative_item": "Noir Midi Dress", "alternative_price": 610}, {"quantity": 500, "price": None})
assert (s["suggested_quantity"], s["suggested_price"], s["alternative_price"]) == (200, 610, 610)
for action in ("COUNTER", "SUSPEND"):
    s = run({"action": action})
    assert (s["suggested_quantity"], s["suggested_price"]) == (120, 1200)
# limited stock, healthy margin: the buyer's price stands; thin margin: the proposed price stands
healthy = dict(trench, margin_healthy=True)
assert run({"action": "COUNTER", "suggested_price": 1140}, report=healthy)["suggested_price"] == 1200
assert run({"action": "COUNTER", "suggested_price": 1300})["suggested_price"] == 1300
# no price anywhere -> catalogue price
assert run({"action": "COUNTER"}, {"quantity": 10, "price": None})["suggested_price"] == 850
# unknown alternative -> counter on the requested item
assert run({"action": "ALTERNATIVE", "alternative_item": "Nope"})["action"] == "COUNTER"
# no stock, unknown item, no quantity -> blocked, no order
for extracted, report in ((asked, {"item_found": True, "item_name": "Ivory Blazer"}),
                          (asked, {"item_found": False}),
                          ({"quantity": None, "price": None}, trench)):
    s = run({"action": "COUNTER"}, extracted, report)
    assert s["suggested_quantity"] == 0 and s["action"] == "SUSPEND" and "no order" in s["blocked"]
print("OK")
