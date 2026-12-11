from functools import reduce
from operator import mul

# map, matrix of fields
M: list[list[int]] = []


def parse_field(s: str) -> int:
    m = {".": 0, "#": 1, "@": 2, "S": 3}
    return m.get(s, -1)


def format_field(f: int) -> str:
    m = " █@S+"
    return m[f] if f in range(len(m)) else "?"


def load():
    global M

    M = []

    with open("09.txt", "r") as f:
        for line in f.read().splitlines():
            M.append([parse_field(c) for c in line])


def print_map(paths: list[list[tuple[int, int]]]):
    global M

    for y in range(len(M)):
        for x in range(len(M[y])):
            # if field is empty, check if field is otherwise part of any of the paths to highlight
            f = M[y][x]
            if f == 0:
                for path in paths:
                    if (x, y) in path:
                        f = 4
            print(format_field(f), end="")
        print("")


def search_robot(x0: int = 0, y0: int = 0) -> tuple[int, int]:
    global M

    for y in range(len(M)):
        for x in range(len(M[y])):
            if y > y0 or (y == y0 and x > x0):
                if M[y][x] == 2:
                    return (x, y)

    return (-1, -1)


# def step_robot(x: int, y: int, )


def solve_robot(x: int, y: int) -> list[tuple[int, int]]:
    if M[y][x] != 2:
        return []

    paths: list[list[tuple[int, int]]] = [[(x, y)]]

    dx = [1, 0, -1, 0]
    dy = [0, -1, 0, 1]

    while True:
        path = paths.pop()
        x1, y1 = path[-1]

        for d in range(4):
            x2 = x1 + dx[d]
            y2 = y1 + dy[d]
            if M[y2][x2] == 3:
                path.append((x2, y2))
                return path
            elif M[y2][x2] == 0 and (x2, y2) not in path:
                newpath = path.copy()
                newpath.append((x2, y2))
                paths.append(newpath)


def solve_all_robots() -> list[list[tuple[int, int]]]:
    paths: list[list[tuple[int, int]]] = []
    x, y = search_robot()
    while x != -1 and y != -1:
        paths.append(solve_robot(x, y))
        x, y = search_robot(x, y)
    return paths


load()
paths = solve_all_robots()
print(paths)
print_map(paths)

sumlens = {}
regions = set([path[0][1] for path in paths])
for path in paths:
    sumlens[path[0][1]] = sumlens.get(path[0][1], 0) + (len(path) - 1)
m = reduce(mul, sumlens.values(), 1)
print(sumlens)
print(m)
