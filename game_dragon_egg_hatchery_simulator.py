"""Dragon Egg Hatchery Simulator.

Incubate eggs at chosen temperatures: heat shapes the hatchling's
element, rarity and stats, while neglect or overheating risks the egg.
"""
import random
from dataclasses import dataclass, field

ELEMENTS = {
    "frost": (10, 22), "storm": (22, 30), "forest": (30, 36),
    "ember": (36, 42), "magma": (42, 55),
}
RARITIES = [(0.55, "Common"), (0.80, "Rare"), (0.93, "Epic"),
            (0.99, "Legendary"), (1.01, "Mythic")]
NAMES = ["Emberlyn", "Frostfang", "Thornscale", "Zephyra", "Obsidian",
         "Sylvaris", "Pyrox", "Glaciera", "Voltwing", "Mossheart"]


@dataclass
class Egg:
    species: str
    ideal_temp: float
    days_to_hatch: int
    health: float = 100.0
    progress: float = 0.0
    temperature: float = 32.0
    history: list = field(default_factory=list)

    @property
    def hatched(self):
        return self.progress >= self.days_to_hatch

    @property
    def viable(self):
        return self.health > 0


@dataclass
class Dragon:
    name: str
    element: str
    rarity: str
    strength: int
    magic: int
    speed: int
    temperament: str

    def power(self):
        return self.strength * 2 + self.magic * 2 + self.speed

    def describe(self):
        return (f"{self.name} the {self.rarity} {self.element} dragon "
                f"(STR {self.strength}, MAG {self.magic}, SPD {self.speed}, "
                f"power {self.power()}, {self.temperament})")


def element_for_temperature(temp):
    for element, (low, high) in ELEMENTS.items():
        if low <= temp < high:
            return element
    return "magma" if temp >= 55 else "frost"


def incubate_day(egg, temp, rng):
    """Advance one day; distance from ideal temp drives health/progress."""
    egg.temperature = temp
    deviation = abs(temp - egg.ideal_temp)
    if deviation <= 3:
        egg.progress += 1.0
        egg.health = min(100, egg.health + 2)
        note = "thriving"
    elif deviation <= 8:
        egg.progress += 0.6
        egg.health -= deviation * 0.8
        note = "uneasy"
    else:
        egg.progress += 0.25
        egg.health -= deviation * 2.2
        note = "in danger"
    egg.health = max(0.0, egg.health)
    egg.history.append((round(temp, 1), note))
    return note


def hatch(egg, rng):
    if not egg.viable:
        return None
    avg_temp = sum(t for t, _ in egg.history) / max(len(egg.history), 1)
    element = element_for_temperature(avg_temp)
    care = egg.health / 100
    roll = min(0.999, rng.random() * (0.7 + 0.5 * care))
    rarity = next(name for limit, name in RARITIES if roll < limit)
    rarity_bonus = {"Common": 0, "Rare": 8, "Epic": 18,
                    "Legendary": 32, "Mythic": 50}[rarity]
    base = lambda: rng.randint(20, 60) + rarity_bonus  # noqa: E731
    temperament = rng.choice(["gentle", "playful", "proud", "sleepy", "fierce"])
    return Dragon(rng.choice(NAMES), element, rarity,
                  base(), base(), base(), temperament)


def run_hatchery(eggs, strategies, seed=42):
    """strategies: per-egg target temperatures cycled day by day."""
    rng = random.Random(seed)
    results = []
    for egg, temps in zip(eggs, strategies):
        day = 0
        while not egg.hatched and egg.viable and day < 60:
            incubate_day(egg, temps[day % len(temps)] + rng.uniform(-1, 1), rng)
            day += 1
        dragon = hatch(egg, rng) if egg.hatched else None
        results.append((egg, dragon, day))
    return results


if __name__ == "__main__":
    eggs = [Egg("Ember Wyvern", 39, 10), Egg("Frost Drake", 16, 12),
            Egg("Forest Serpent", 33, 9), Egg("Storm Roc-Dragon", 26, 11),
            Egg("Magma Titan", 47, 14), Egg("Neglected Egg", 33, 10)]
    strategies = [[39, 40, 38], [16, 17, 15], [33, 34, 32],
                  [26, 27, 25], [47, 46, 48], [55, 8, 55]]
    for egg, dragon, days in run_hatchery(eggs, strategies, seed=5):
        if dragon:
            print(f"{egg.species}: hatched in {days} days -> {dragon.describe()}")
        else:
            print(f"{egg.species}: failed to hatch (health {egg.health:.0f})")
    print("\nElement guide (temperature ranges):")
    for element, (low, high) in ELEMENTS.items():
        print(f"  {element}: {low}-{high}C")
