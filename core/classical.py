import random
import math

def look_at(trace, space, i, target):
    """Look at item number i. This costs one query. Returns True if it is a target."""
    is_match = space[i] in target
    trace.append({"step": len(trace) + 1, "index": i, "value": space[i], "match": is_match})
    return is_match

def linear_search(space, target):
    """Check item 0, then 1, then 2, ... until we find the target."""
    trace = []
    for i in range(len(space)):
        if look_at(trace, space, i, target):
            return {"found": i, "queries": len(trace), "trace": trace}
    return {"found": None, "queries": len(trace), "trace": trace}

def reverse_linear_search(space, target):
    """Same as linear search, but start at the END and walk backwards."""
    trace = []
    for i in range(len(space) - 1, -1, -1):          # N-1, N-2, ..., 1, 0
        if look_at(trace, space, i, target):
            return {"found": i, "queries": len(trace), "trace": trace}
    return {"found": None, "queries": len(trace), "trace": trace}

def random_search(space, target, seed=0):
    """Shuffle the order first, then check the items in that order.
    No item is checked twice."""
    order = list(range(len(space)))
    random.Random(seed).shuffle(order)               # random order of positions
    trace = []
    for i in order:
        if look_at(trace, space, i, target):
            return {"found": i, "queries": len(trace), "trace": trace}
    return {"found": None, "queries": len(trace), "trace": trace}


def random_guess_search(space, target, seed=0):
    """Pick a random item every time. The same item can be picked again.
    It gives up after 4 x N guesses, so it can fail."""
    rng = random.Random(seed)
    max_guesses = 4 * len(space)
    trace = []
    for _ in range(max_guesses):
        i = rng.randrange(len(space))                # a random position
        if look_at(trace, space, i, target):
            return {"found": i, "queries": len(trace), "trace": trace}
    return {"found": None, "queries": len(trace), "trace": trace}

METHODS = {
    "Linear search": {
        "function": linear_search, "sorted": False, "random": False, "big_o": "O(N)",
        "about": "Checks items from the start, one by one.",
        "note": None},
    "Reverse linear search": {
        "function": reverse_linear_search, "sorted": False, "random": False, "big_o": "O(N)",
        "about": "Checks items from the end, one by one.",
        "note": None},
    "Random search (no repeats)": {
        "function": random_search, "sorted": False, "random": True, "big_o": "O(N)",
        "about": "Checks items in a shuffled order. The cost does not depend on where the target is.",
        "note": None},
    "Random guessing (repeats allowed)": {
        "function": random_guess_search, "sorted": False, "random": True, "big_o": "O(N)",
        "about": "Picks a random item each time and may pick the same one again.",
        "note": "Random guessing can fail: it gives up after 4N guesses. "
                "This is also what Grover does with 0 iterations."}
}


def available_methods(M):
    """Names for the dropdown. (Methods that need a sorted list only allow one target.)"""
    names = []
    for name, info in METHODS.items():
        if info["sorted"] and M != 1:
            continue
        names.append(name)
    return names


def run_method(name, N, targets, seed=0):
    """Run one method on the list [0, 1, ..., N-1] and return its result."""
    info = METHODS[name]
    space = list(range(N))
    if info["random"]:
        return info["function"](space, list(targets), seed)
    return info["function"](space, list(targets))


def expected_queries(name, N, M):
    """Average number of queries (M = number of targets)."""
    if name == "Random guessing (repeats allowed)":
        return N / M                      # each guess hits with chance M/N
    return (N + 1) / (M + 1)              # linear, reverse, random search


def worst_queries(name, N, M):
    """Largest number of queries the method can need."""
    if name == "Random guessing (repeats allowed)":
        return 4 * N                      # it gives up after 4N guesses
    return N - M + 1                      # the target is the last item it checks

def success_within(name, N, M, k):
    """Chance the method has found a target after k queries."""
    if k <= 0:
        return 0.0
    if name == "Random guessing (repeats allowed)":
        return 1 - (1 - M / N) ** k
    if k > N - M:
        return 1.0
    return 1 - math.comb(N - M, k) / math.comb(N, k)