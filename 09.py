from copy import deepcopy

parse_map = {"#": 5, ".": 0, "|": 4, "-": 8, "F": 7, "7": 9, "L": 1, "J": 3}
format_map = "·┗ ┛┃▒ ┏━┓"
cost_map = {4: 2, 8: 3, 7: 5, 9: 7, 1: 11, 3: 13, 0: 0, 5: 0}

dx = [1, 0, -1, 0]
dy = [0, 1, 0, -1]
dc = "→↓←↑?"

can_map = {
    0: (1, 1, 1, 1),
    1: (1, 0, 0, 1),
    3: (0, 0, 1, 1),
    4: (0, 1, 0, 1),
    5: (0, 0, 0, 0),
    7: (1, 1, 0, 0),
    8: (1, 0, 1, 0),
    9: (0, 1, 1, 0),
}

does_map = {
    0: (0, 0, 0, 0),
    1: (1, 0, 0, 1),
    3: (0, 0, 1, 1),
    4: (0, 1, 0, 1),
    5: (0, 0, 0, 0),
    7: (1, 1, 0, 0),
    8: (1, 0, 1, 0),
    9: (0, 1, 1, 0),
}

# (dir, field) -> dir
walk_map = {
    (1, 4): 1,
    (3, 4): 3,
    (0, 8): 0,
    (2, 8): 2,
    (3, 7): 0,
    (2, 7): 1,
    (3, 9): 2,
    (0, 9): 1,
    (1, 3): 2,
    (0, 3): 3,
    (1, 1): 0,
    (2, 1): 3,
}


conn_map = {dir: idx for idx, dir in does_map.items()}

opt_map = {opt: fld for fld, opt in does_map.items() if sum(opt) == 2}


def parse_field(s: str) -> int:
    global parse_map
    return parse_map.get(s, -1)


def format_field(f: int) -> str:
    global format_map
    return format_map[f] if f in range(len(format_map)) else "?"


def load(fn: str) -> list[list[int]]:
    M = []

    with open(fn, "r") as f:
        for line in f.read().splitlines():
            M.append([parse_field(c) for c in line])
    return M


def print_map(M: list[list[int]]):
    for y in range(len(M)):
        for x in range(len(M[y])):
            print(format_field(M[y][x]), end="")
        print("")


def get_field_opts(M: list[list[int]], x: int, y: int) -> tuple[int, int, int, int]:
    opts_list = [2] * 4
    for d in range(4):
        xd = x + dx[d]
        yd = y + dy[d]
        f = get_field(M, xd, yd)
        od = (d + 2) % 4  # opposite direction
        can = can_map[f][od]
        does = does_map[f][od]
        if not can:
            opts_list[d] = 0
        elif does:
            opts_list[d] = 1
    return (opts_list[0], opts_list[1], opts_list[2], opts_list[3])


def opts_counts(opts: tuple[int, int, int, int]) -> tuple[int, int, int]:
    return (
        sum(1 if o == 0 else 0 for o in opts),
        sum(1 if o == 1 else 0 for o in opts),
        sum(1 if o == 2 else 0 for o in opts),
    )


def infer_field(
    x: int, y: int, map: dict[int, tuple[int, int, int, int]]
) -> tuple[int, int, int, int]:
    cons_list = [-1] * 4
    for d in range(4):
        xd = x + dx[d]
        yd = y + dy[d]
        if xd < 0 or xd >= len(MM[y]) or yd < 0 or yd >= len(MM):
            cons_list[d] = 0
        else:
            cons_list[d] = map[MM[yd][xd]][(d + 2) % 4]
    cons_tup: tuple[int, int, int, int] = (
        cons_list[0],
        cons_list[1],
        cons_list[2],
        cons_list[3],
    )
    return cons_tup


# fill empty fields where there are or can only be exactly 2 connections
# return true if circle found with length at least max_circle_length
# return false if shorter circle found
def infer_map(M: list[list[int]], max_circle_length: int = 0) -> bool:
    update = True
    while update:
        update = False
        for y in range(len(M)):
            for x in range(len(M[y])):
                if M[y][x] == 0:
                    # check existing connections in neighborhood
                    does = infer_field(x, y, does_map)
                    if sum(does) == 2:
                        M[y][x] = conn_map[does]
                        update = True
                    else:
                        can = infer_field(x, y, can_map)
                        if sum(can) == 2:
                            M[y][x] = conn_map[can]
                            update = True
                    if update and max_circle_length > 0:
                        c = check_circle(M, x, y)
                        if c > 0 and c < max_circle_length:
                            # with the new field there is a circle shorter than needed
                            return False
    return True


# fill empty fields where there are or can only be exactly 2 connections
# return true if circle found with length at least max_circle_length
# return false if shorter circle found
def infer_map2(M: list[list[int]], max_circle_length: int = 0) -> bool:
    update = True
    while update:
        update = False
        for y in range(len(M)):
            for x in range(len(M[y])):
                if M[y][x] == 0:
                    opts = get_field_opts(M, x, y)
                    counts = opts_counts(opts)

                    if counts[1] == 2:
                        opts1 = tuple(1 if o == 1 else 0 for o in opts)
                        assert len(opts1) == 4
                        M[y][x] = opt_map[opts1]
                        update = True

                    elif counts[0] == 2:
                        opts0 = tuple(0 if o == 0 else 1 for o in opts)
                        assert len(opts0) == 4
                        M[y][x] = opt_map[opts0]
                        update = True

                    if update and max_circle_length > 0:
                        c = check_circle(M, x, y)
                        if c > 0 and c < max_circle_length:
                            # with the new field there is a circle shorter than needed
                            return False
    return True


def field_cost(x: int, y: int, f: int) -> int:
    return (1 + x * 1000 + y) * cost_map[f]


def map_cost(M: list[list[int]]) -> int:
    cost = 0
    for y in range(len(M)):
        for x in range(len(M[y])):
            cost += field_cost(x, y, M[y][x])
    return cost


# return 0 if no circle found, circle length otherwise
def check_circle(M: list[list[int]], x: int, y: int) -> int:
    # print("Check circle begin")
    x0 = x
    y0 = y
    d = -1
    s = 0
    while True:
        # print(f"At ({x},{y})")
        # check if arrived at beginning
        if x == x0 and y == y0 and d != -1:
            # print("Arrived")
            return s
        does = does_map[M[y][x]]
        # print(f"Available directions. {does}")
        # check if there is way forward
        if sum(does) == 0:
            # print("Dead end")
            return 0
        # walk to next direction, or pick first direction
        # print(f"Arrived from: {dc[d] if d >= 0 else '?'}", end="")
        d = walk_map[d, M[y][x]] if d != -1 else does.index(1)
        # print(f", going to: {dc[d]}")
        x += dx[d]
        y += dy[d]
        s += 1


def copy_map(M: list[list[int]]) -> list[list[int]]:
    return deepcopy(M)
    # return [row.copy() for row in M]


def max_circle_length(M: list[list[int]]) -> int:
    return sum(1 if f != 5 else 0 for row in M for f in row)


def get_field(M: list[list[int]], x: int, y: int) -> int:
    if 0 <= y and y < len(M) and 0 <= x and x < len(M[y]):
        return M[y][x]
    else:
        return 5


# get first field where it is worth to try
# worthiness = empty AND 1x 1 AND 1x 0 in opts
def get_first_to_try(M: list[list[int]]) -> tuple[int, int]:
    for y in range(len(M)):
        for x in range(len(M[y])):
            if M[y][x] == 0:
                opts = get_field_opts(M, x, y)
                counts = opts_counts(opts)
                if counts[0] == 1 and counts[1] == 1:
                    print(f"({x}, {y}) -- opts: {opts}, counts: {counts}")
                    return x, y
    return -1, -1


def resolve_map(M: list[list[int]]) -> list[list[int]]:
    mcl = max_circle_length(M)
    print("M:")
    print_map(M)
    M0 = copy_map(M)
    print("M0:")
    print_map(M0)
    infer_map2(M0, mcl)
    print("M0 inferred:")
    print_map(M0)
    nodes: list[list[list[int]]] = [M0]

    while True:
        print(f"{len(nodes)} nodes to consider, considering:")
        if len(nodes) == 0:
            break
        M0 = nodes.pop()
        print_map(M0)
        input()
        # search for empty field
        xe, ye = get_first_to_try(M0)
        if xe == -1 and ye == -1:
            if check_circle(M0, 0, 0) == mcl:
                # no field to fill and fount the max length circle => success
                return M0
            else:
                # dead end
                continue
        # could be optimized, get_first_to_try already calculated
        opt = get_field_opts(M0, xe, ye)

        print(opt)
        seq01 = iter(range(2))
        opt1 = tuple(o if o != 2 else next(seq01) for o in opt)
        assert len(opt1) == 4
        M1 = copy_map(M0)
        M1[ye][xe] = opt_map[opt1]
        if infer_map(M1, mcl):
            nodes.append(M1)

        seq10 = iter(range(2))
        opt2 = tuple(o if o != 2 else next(seq10) for o in opt)
        assert len(opt2) == 4
        M2 = copy_map(M0)
        M2[ye][xe] = opt_map[opt2]
        if infer_map(M2, mcl):
            nodes.append(M2)
    return []


MM = load("09_test.txt")
print_map(MM)
# infer_map(MM, 98)
# print_map(MM)
resmap = resolve_map(MM)
print(resmap)
