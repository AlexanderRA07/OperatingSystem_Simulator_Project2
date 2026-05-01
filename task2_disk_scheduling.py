"""
Task #2 - Disk Scheduling Simulator
=====================================
Simulates four classic disk-head scheduling algorithms on a disk with
cylinders 0–4999:

  FCFS  : First-Come, First-Served — service requests in arrival order.
  SSTF  : Shortest Seek Time First — always jump to the nearest unserviced
           cylinder, minimising individual seeks but risking starvation.
  SCAN  : "Elevator" — head sweeps in one direction servicing requests,
           reverses at the end (or last request), then sweeps back.
  C-SCAN: Circular SCAN — head sweeps in one direction only; when it
           reaches the end it jumps back to cylinder 0 without servicing
           on the return trip, giving a more uniform wait time.

For SCAN and C-SCAN the head direction is inferred from the PREVIOUS
head position supplied by the user:
  direction = "up"  if current > previous  else "down"

Metrics reported per algorithm:
  • Total head movement  (sum of absolute cylinder-to-cylinder distances)
  • Total direction changes (count of reversals in traversal order)
"""

import random
import os
import sys

# ─────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────
NUM_CYLINDERS = 5000          # cylinders numbered 0 … 4999
MAX_CYLINDER  = NUM_CYLINDERS - 1
NUM_RANDOM_REQUESTS = 1000
INPUT_FILE = "input.txt"


# ═══════════════════════════════════════════════════════════════════
# Utility helpers
# ═══════════════════════════════════════════════════════════════════

def count_direction_changes(positions):
    """
    Given an ordered list of cylinder positions (including the starting
    head position), count how many times the head reverses direction.

    A direction change occurs when three consecutive positions switch
    from ascending to descending (or vice-versa).
    """
    changes = 0
    for i in range(1, len(positions) - 1):
        prev_dir = positions[i]     - positions[i - 1]
        next_dir = positions[i + 1] - positions[i]
        # A sign flip (one positive, one negative) is a reversal
        if prev_dir != 0 and next_dir != 0:
            if (prev_dir > 0) != (next_dir > 0):
                changes += 1
    return changes


def total_movement(positions):
    """Sum of absolute steps between consecutive positions in the list."""
    return sum(abs(positions[i] - positions[i - 1])
               for i in range(1, len(positions)))


def print_results(name, positions):
    """Display head-movement and direction-change metrics for one algorithm."""
    movement = total_movement(positions)
    changes  = count_direction_changes(positions)
    print(f"  {name:<8}  Total movement: {movement:6}   Direction changes: {changes}")


# ═══════════════════════════════════════════════════════════════════
# Algorithm implementations
# ═══════════════════════════════════════════════════════════════════

# ─────────────────────────────────────────────
# FCFS – First-Come, First-Served
# ─────────────────────────────────────────────
def fcfs(start, requests):
    """
    Service requests in the exact order they arrive.
    No reordering is performed; the head simply moves from one
    queued cylinder to the next.
    Returns the full traversal list (including start position).
    """
    return [start] + list(requests)


# ─────────────────────────────────────────────
# SSTF – Shortest Seek Time First
# ─────────────────────────────────────────────
def sstf(start, requests):
    """
    Greedily pick the request closest to the current head position.
    After each service the remaining queue is re-evaluated, so the
    nearest cylinder at that instant is chosen next.

    This minimises each individual seek but can starve far requests.
    """
    pending    = list(requests)
    current    = start
    traversal  = [current]

    while pending:
        # Find the request with the smallest absolute distance
        nearest = min(pending, key=lambda r: abs(r - current))
        traversal.append(nearest)
        pending.remove(nearest)
        current = nearest

    return traversal


# ─────────────────────────────────────────────
# SCAN – Elevator Algorithm
# ─────────────────────────────────────────────
def scan(start, prev, requests):
    """
    Head moves in its current direction servicing all requests it
    encounters; when no more requests lie ahead it reverses and
    services the remaining requests on the way back.

    Direction is inferred from the previous head position:
      prev < start  →  currently moving upward   (toward higher cylinders)
      prev > start  →  currently moving downward  (toward lower cylinders)

    The head travels to cylinder 0 or MAX_CYLINDER at the reversal
    point (standard SCAN behaviour).
    """
    direction  = "up" if start > prev else "down"
    pending    = sorted(set(requests))    # sort for easy splitting
    traversal  = [start]

    # Split requests into those above and below (or at) current position
    below = [r for r in pending if r <= start]   # ≤ current
    above = [r for r in pending if r >  start]   # > current

    if direction == "up":
        # Service higher cylinders first, then sweep back through lower
        for r in above:                    # ascending
            traversal.append(r)
        traversal.append(MAX_CYLINDER)     # reach the top end
        for r in reversed(below):          # descending on return
            traversal.append(r)
    else:
        # Service lower cylinders first, then sweep up through higher
        for r in reversed(below):          # descending
            traversal.append(r)
        traversal.append(0)                # reach the bottom end
        for r in above:                    # ascending on return
            traversal.append(r)

    return traversal


# ─────────────────────────────────────────────
# C-SCAN – Circular SCAN
# ─────────────────────────────────────────────
def cscan(start, prev, requests):
    """
    Head sweeps in one direction only (upward by default after resolving
    direction from prev vs start), servicing requests along the way.
    When it reaches the highest pending cylinder (or MAX_CYLINDER) it
    jumps to cylinder 0 and resumes sweeping upward — it does NOT
    service requests on the return jump.

    This provides a more uniform wait time than standard SCAN because
    each cylinder is revisited at regular intervals.
    """
    direction = "up" if start > prev else "down"
    pending   = sorted(set(requests))
    traversal = [start]

    below = [r for r in pending if r <= start]
    above = [r for r in pending if r >  start]

    if direction == "up":
        # Service above first, jump to 0, then service below
        for r in above:
            traversal.append(r)
        if below:
            # Represent the wrap-around: go to end, jump to 0, go to first lower req
            traversal.append(MAX_CYLINDER)   # reach top
            traversal.append(0)              # wrap to bottom (no servicing)
            for r in below:
                traversal.append(r)
    else:
        # Moving downward: service below first, jump to MAX, then service above
        for r in reversed(below):
            traversal.append(r)
        if above:
            traversal.append(0)              # reach bottom
            traversal.append(MAX_CYLINDER)   # wrap to top (no servicing)
            for r in reversed(above):
                traversal.append(r)

    return traversal


# ═══════════════════════════════════════════════════════════════════
# Request source helpers
# ═══════════════════════════════════════════════════════════════════

def generate_random_requests():
    """Produce 1,000 random cylinder numbers in range [0, MAX_CYLINDER]."""
    return [random.randint(0, MAX_CYLINDER) for _ in range(NUM_RANDOM_REQUESTS)]


def load_requests_from_file(path):
    """
    Read cylinder request numbers from a text file (one per line).
    Lines that are blank or non-numeric are silently skipped.
    Returns an empty list and prints a warning if the file is missing.
    """
    if not os.path.exists(path):
        print(f"  [Warning] '{path}' not found — skipping file-based test.")
        return []

    requests = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line.isdigit():
                val = int(line)
                if 0 <= val <= MAX_CYLINDER:
                    requests.append(val)
                else:
                    print(f"  [Warning] Cylinder {val} out of range — skipped.")
    return requests


# ═══════════════════════════════════════════════════════════════════
# Run one full scenario (all four algorithms) on a request list
# ═══════════════════════════════════════════════════════════════════

def run_scenario(label, start, prev, requests):
    """
    Execute all four scheduling algorithms against the given request list,
    then print a formatted results table.

    'prev' is only used by SCAN/C-SCAN to determine head direction.
    """
    print(f"\n{'─'*55}")
    print(f"  Scenario : {label}")
    print(f"  Requests : {len(requests)}  |  Head: {start}  |  Prev: {prev}")
    print(f"{'─'*55}")

    # FCFS — order-preserving, direction-unaware
    print_results("FCFS",   fcfs(start, requests))

    # SSTF — greedy nearest-first
    print_results("SSTF",   sstf(start, requests))

    # SCAN — bidirectional elevator (needs direction context)
    print_results("SCAN",   scan(start, prev, requests))

    # C-SCAN — unidirectional with wrap-around
    print_results("C-SCAN", cscan(start, prev, requests))


# ═══════════════════════════════════════════════════════════════════
# Input block: read head positions from the user
# ═══════════════════════════════════════════════════════════════════

def read_cylinder(prompt):
    """Read and validate a cylinder position from the console."""
    while True:
        try:
            val = int(input(prompt))
            if 0 <= val <= MAX_CYLINDER:
                return val
            print(f"  Must be in range 0 – {MAX_CYLINDER}.")
        except ValueError:
            print("  Please enter a valid integer.")


# ═══════════════════════════════════════════════════════════════════
# Main entry point
# ═══════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 55)
    print("  Disk Scheduling Simulator")
    print(f"  Disk: cylinders 0 – {MAX_CYLINDER}")
    print("=" * 55)

    # ── Head position input ──────────────────────────────────
    current_head = read_cylinder("\nEnter current head position : ")
    prev_head    = read_cylinder("Enter previous head position: ")

    if current_head == prev_head:
        print("  [Note] current == previous; SCAN/C-SCAN will default to 'down'.")

    # ── Case 1: 1,000 random cylinder requests ───────────────
    random_reqs = generate_random_requests()
    run_scenario("1,000 random requests", current_head, prev_head, random_reqs)

    # ── Case 2: requests from input.txt ─────────────────────
    file_reqs = load_requests_from_file(INPUT_FILE)
    if file_reqs:
        run_scenario(f"Requests from '{INPUT_FILE}'",
                     current_head, prev_head, file_reqs)
    else:
        print(f"\n  [Skipped] No valid requests loaded from '{INPUT_FILE}'.")

    print()
