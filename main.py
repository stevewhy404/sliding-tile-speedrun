"""Exact minimum moves for batches of 15-puzzles at most 16 moves from goal.

Meet in the middle: breadth-first search outward from the goal to a depth D
(chosen by batch size), then, for each board not in that table, test whether
it lies within a few moves of the table.  The blank's colour fixes the
parity of the answer and every board is at most 16 moves out, so the only
depths above D that need testing are the same-parity depths below the
maximum (16 for even, 15 for odd); if none of them reaches the table, the
answer is that maximum.  For the usual 256-board batch D is 11, so an even
board only needs its 1-move neighbours checked (depth 12) and then its
3-move neighbourhood (14, else 16), and an odd board its 2-move
neighbourhood (13, else 15); that case is unrolled below instead of walking
a stack.  Boards are packed four bits per tile into one int, with the blank
nibble zero, so a move is two XORs.
"""

import os

GOAL = 0x0FEDCBA987654321

# MOVES[blank] = ((neighbour, blank_shift, neighbour_shift), ...), shifts
# being four times the cell index.
MOVES = (
    ((4, 0, 16), (1, 0, 4)),  # blank 0
    ((5, 4, 20), (0, 4, 0), (2, 4, 8)),  # blank 1
    ((6, 8, 24), (1, 8, 4), (3, 8, 12)),  # blank 2
    ((7, 12, 28), (2, 12, 8)),  # blank 3
    ((0, 16, 0), (8, 16, 32), (5, 16, 20)),  # blank 4
    ((1, 20, 4), (9, 20, 36), (4, 20, 16), (6, 20, 24)),  # blank 5
    ((2, 24, 8), (10, 24, 40), (5, 24, 20), (7, 24, 28)),  # blank 6
    ((3, 28, 12), (11, 28, 44), (6, 28, 24)),  # blank 7
    ((4, 32, 16), (12, 32, 48), (9, 32, 36)),  # blank 8
    ((5, 36, 20), (13, 36, 52), (8, 36, 32), (10, 36, 40)),  # blank 9
    ((6, 40, 24), (14, 40, 56), (9, 40, 36), (11, 40, 44)),  # blank 10
    ((7, 44, 28), (15, 44, 60), (10, 44, 40)),  # blank 11
    ((8, 48, 32), (13, 48, 52)),  # blank 12
    ((9, 52, 36), (12, 52, 48), (14, 52, 56)),  # blank 13
    ((10, 56, 40), (13, 56, 52), (15, 56, 60)),  # blank 14
    ((11, 60, 44), (14, 60, 56)),  # blank 15
)

# CONTRIB[pos] maps a tile token to its packed contribution at that cell, so
# a board packs with one C-level map/sum over its sixteen tokens.
_TOKENS = (b"0", b"1", b"2", b"3", b"4", b"5", b"6", b"7",
           b"8", b"9", b"10", b"11", b"12", b"13", b"14", b"15")
CONTRIB = [{_TOKENS[tile]: tile << (pos << 2) for tile in range(16)}
           for pos in range(16)]


def build_table(depth):
    """All boards within `depth` moves of the goal, mapped to their depth."""
    seen = {GOAL: 0}
    frontier = [(GOAL, 15)]
    for d in range(1, depth + 1):
        new = []
        append = new.append
        for state, blank in frontier:
            for nb, sb, sn in MOVES[blank]:
                tile = (state >> sn) & 15
                ns = state ^ (tile << sb) ^ (tile << sn)
                if ns not in seen:
                    seen[ns] = d
                    append((ns, nb))
        frontier = new
    return seen


def reaches_table(state, blank, radius, seen):
    """True if some board exactly `radius` moves away is in the table."""
    stack = [(state, blank, -1, radius)]
    pop = stack.pop
    append = stack.append
    while stack:
        state, blank, prev, left = pop()
        if not left:
            if state in seen:
                return True
            continue
        left -= 1
        for nb, sb, sn in MOVES[blank]:
            if nb != prev:
                tile = (state >> sn) & 15
                append((state ^ (tile << sb) ^ (tile << sn), nb, blank, left))
    return False


def solve(state, blank, depth, seen):
    found = seen.get(state)
    if found is not None:
        return found
    parity = ((blank >> 2) + (blank & 3)) & 1
    maximum = 15 if parity else 16
    candidate = depth + 1
    if candidate & 1 != parity:
        candidate += 1
    while candidate < maximum:
        if reaches_table(state, blank, candidate - depth, seen):
            return candidate
        candidate += 2
    return maximum


def solve_batch_11(boards, seen):
    """The depth-11 table case, unrolled: radii 1 and 3 (even), 2 (odd)."""
    answers = []
    append = answers.append
    get = seen.get
    for state, blank in boards:
        found = get(state)
        if found is not None:
            append(found)
            continue
        if ((blank >> 2) + (blank & 3)) & 1:
            answer = 15
            for nb, sb, sn in MOVES[blank]:
                tile = (state >> sn) & 15
                state1 = state ^ (tile << sb) ^ (tile << sn)
                for nb2, sb2, sn2 in MOVES[nb]:
                    if nb2 != blank:
                        tile = (state1 >> sn2) & 15
                        if state1 ^ (tile << sb2) ^ (tile << sn2) in seen:
                            answer = 13
                            break
                if answer == 13:
                    break
            append(answer)
        else:
            # Every 1-move neighbour first: a 3-move hit under one neighbour
            # must not mask a depth-12 board whose table neighbour comes
            # later in the move order.
            neighbours = []
            answer = 16
            for nb, sb, sn in MOVES[blank]:
                tile = (state >> sn) & 15
                state1 = state ^ (tile << sb) ^ (tile << sn)
                if state1 in seen:
                    answer = 12
                    break
                neighbours.append((state1, nb))
            if answer == 16:
                for state1, nb in neighbours:
                    for nb2, sb2, sn2 in MOVES[nb]:
                        if nb2 == blank:
                            continue
                        tile = (state1 >> sn2) & 15
                        state2 = state1 ^ (tile << sb2) ^ (tile << sn2)
                        for nb3, sb3, sn3 in MOVES[nb2]:
                            if nb3 != nb:
                                tile = (state2 >> sn3) & 15
                                if state2 ^ (tile << sb3) ^ (tile << sn3) in seen:
                                    answer = 14
                                    break
                        if answer == 14:
                            break
                    if answer == 14:
                        break
            append(answer)
    return answers


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        tokens = fh.read().split()
    total = int(tokens[0])

    # Deeper table, shallower per-board search.  The crossover points come
    # from the table sizes (states within D of the goal) against the search
    # tree each board walks; 256-board batches want D=11, a single board D=7.
    if total > 192:
        depth = 11
    elif total > 48:
        depth = 10
    elif total > 12:
        depth = 9
    elif total > 2:
        depth = 8
    else:
        depth = 7
    seen = build_table(depth)

    boards = []
    append = boards.append
    for i in range(1, 1 + 16 * total, 16):
        cells = tokens[i:i + 16]
        append((sum(map(dict.get, CONTRIB, cells)), cells.index(b"0")))

    if depth == 11:
        answers = solve_batch_11(boards, seen)
    else:
        answers = [solve(state, blank, depth, seen) for state, blank in boards]

    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(map(str, answers)))
        fh.write("\n")


if __name__ == "__main__":
    main()
