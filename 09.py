from datetime import datetime

# map, matrix of fields
M: list[list[int]] = []
DR: list[list[int]] = []
DS: list[list[int]] = []

dx = [1, 0, 0, -1]
dy = [0, 1, -1, 0]
dc = "→↓↑←?"
MAXDIST = 9999


def parse_field(s: str) -> int:
    m = {".": 0, "#": 1, "@": 2, "S": 3}
    return m.get(s, -1)


def format_field(f: int) -> str:
    m = " █@S+·"
    return m[f] if f in range(len(m)) else "?"


def load():
    global M

    M = []

    with open("09a.txt", "r") as f:
        for line in f.read().splitlines():
            M.append([parse_field(c) for c in line])


def print_map(paths: list[list[tuple[int, int]]]):
    global M

    for y in range(len(M)):
        for x in range(len(M[y])):
            # if field is empty, check if field is otherwise part of any of the paths to highlight
            f = M[y][x]
            if f == 0 or f == 5:
                for i, path in enumerate(paths):
                    if (x, y) in path:
                        if i == 0 or i == len(paths) - 1:
                            f = 3
                        else:
                            f = 4
            print(format_field(f), end="")
        print("")


def print_dist(D: list[list[int]]):
    for y in range(len(M)):
        for x in range(len(M[y])):
            c = chr(ord("a") + D[y][x]) if D[y][x] != MAXDIST else "█"
            print(c, end="")
        print("")


def path_to_dir(path: list[list[tuple[int, int]]]) -> str:
    dirs = ""
    robot_coors_prev = None
    for robot_coors in path:
        if robot_coors_prev is not None:
            for rob in range(len(robot_coors)):
                d = 4
                for dd in range(len(dx)):
                    x0 = robot_coors_prev[rob][0]
                    y0 = robot_coors_prev[rob][1]
                    x1 = robot_coors[rob][0]
                    y1 = robot_coors[rob][1]
                    if x0 + dx[dd] == x1 and y0 + dy[dd] == y1:
                        d = dd
                        dirs += dc[d]
                        break
                if d != 4:
                    break
        robot_coors_prev = robot_coors
    return dirs


def search_robot(x0: int = 0, y0: int = 0) -> tuple[int, int]:
    global M

    for y in range(len(M)):
        for x in range(len(M[y])):
            if y > y0 or (y == y0 and x > x0):
                if M[y][x] == 2:
                    return (x, y)

    return (-1, -1)


def search_robot_row(x0: int = 0, y0: int = 0) -> list[tuple[int, int]]:
    global M

    robot_coors: list[tuple[int, int]] = []

    for y in range(len(M)):
        for x in range(len(M[y])):
            if y > y0 or (y == y0 and x > x0):
                if M[y][x] == 2:
                    robot_coors.append((x, y))
        if len(robot_coors) > 0:
            return robot_coors

    return []


def solve_robot(x: int, y: int) -> list[tuple[int, int]]:
    global dx, dy

    if M[y][x] != 2:
        return []

    paths: list[list[tuple[int, int]]] = [[(x, y)]]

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


def dist(D: list[list[int]], path: list[list[tuple[int, int]]]) -> int:
    max_dist = 0
    sum_dist = 0
    for x, y in path[-1]:
        max_dist = max(max_dist, D[y][x])
        sum_dist += D[y][x]
    return max_dist  # * 1000 + sum_dist


def heur_fn_dist(path: list[list[tuple[int, int]]]) -> int:
    # return dist(path)
    return len(path) + dist(DS, path)  # + dist(DR, path)


def scan_distances(from_field: int) -> list[list[int]]:
    global M
    global MAXDIST

    D: list[list[int]] = [[]] * len(M)
    for y in range(len(M)):
        D[y] = [MAXDIST] * len(M[y])

    for y in range(len(M)):
        for x in range(len(M[y])):
            if M[y][x] == from_field:
                D[y][x] = 0

    updated = True
    while updated:
        updated = False
        for y in range(1, len(M)):
            for x in range(1, len(M[y])):
                if M[y][x] in [0, 2, 3] and D[y][x] == MAXDIST:
                    min_neighbor = MAXDIST
                    for d in range(len(dx)):
                        min_neighbor = min(min_neighbor, D[y + dy[d]][x + dx[d]])
                    if min_neighbor != MAXDIST:
                        D[y][x] = min_neighbor + 1
                        updated = True

    return D


def is_endstate(path: list[list[tuple[int, int]]]) -> bool:
    all_robots_safe = True
    for x, y in path[-1]:
        if M[y][x] != 3:
            all_robots_safe = False
    return all_robots_safe


def solve_robot_row(
    robot_coors: list[tuple[int, int]], debug=False
) -> list[list[tuple[int, int]]]:
    global dx, dy, DR, DS

    for coor in robot_coors:
        if M[coor[1]][coor[0]] != 2:
            return []

    paths: list[list[list[tuple[int, int]]]] = [[robot_coors]]

    print()

    last_print_time = datetime.now()

    evaluated_paths: list[list[list[tuple[int, int]]]] = []

    while True:
        if debug:
            input()
            print("")
            print(f"Queue length {len(paths)}")
            # for i in range(len(paths)):
            #     print(f"paths[{i}] = {str(paths[i])}")

        path = paths.pop(0)

        if is_endstate(path):
            print()
            return path

        if path in evaluated_paths:
            print("!!!")
            print("!!!")
            print("!!!")
            print("!!!")
            print("!!!")
            continue

        evaluated_paths.append(path)

        if not debug:
            print_time = datetime.now()
            if (print_time - last_print_time).total_seconds() > 0.1:
                last_print_time = print_time
                print(
                    f"\rQueue len: {len(path) + 1:4} | Path len: {len(path):4} | Path dist R: {dist(DR, path):4} | Path dist S: {dist(DS, path):4}",
                    end="",
                )

        if debug:
            print(f"Considering path of len: {len(path)}")
            print(path_to_dir(path))
            print_map(path)

        robot_coors = path[-1]

        for d in range(4):
            new_robot_coors = []
            reverted_count = 0
            dist_delta = 0
            for robot_coor in robot_coors:
                x1 = robot_coor[0]
                y1 = robot_coor[1]
                x2 = x1 + dx[d]
                y2 = y1 + dy[d]
                if M[y2][x2] == 1:
                    # revert due to wall
                    x2 = x1
                    y2 = y1
                    reverted_count += 1
                new_robot_coors.append((x2, y2))
                dist_delta += DS[y2][x2] - DS[y1][x1]

            if debug:
                print(f"Considering dir {d}")

            # ignore direction if none of the robots could move
            if reverted_count == len(robot_coors):
                if debug:
                    print("Drop, no movement")
                continue

            # ignore direction if arrived to exactly same coors
            if new_robot_coors in path:
                if debug:
                    print("Drop, exact same position already charted")
                continue

            # ignore direction if total of distances increase
            if dist_delta > 1:
                if debug:
                    print(f"Drop, total distance increased by {dist_delta}")
                continue

            # print(f"Dist delta {dist_delta}")

            newpath = path.copy()
            newpath.append(new_robot_coors)

            if debug:
                print("Added path")

            paths.append(newpath)

        # heuristics
        paths.sort(key=heur_fn_dist)
        # paths.sort(key=heur_fn, reverse=True)
        # paths.sort(key=lambda path: 4 * len(path) + heur_fn(path))
        # paths.sort(key=lambda path: sum(map(sum, path[-1])), reverse=True)

    return []


def solve_all_robots() -> list[list[tuple[int, int]]]:
    paths: list[list[tuple[int, int]]] = []
    x, y = search_robot()
    while x != -1 and y != -1:
        paths.append(solve_robot(x, y))
        x, y = search_robot(x, y)
    return paths


load()
DR = scan_distances(2)
DS = scan_distances(3)
print_dist(DR)
print()
print_dist(DS)
paths = solve_all_robots()

for path in paths:
    for x, y in path:
        if M[y][x] == 0:
            M[y][x] = 5

robot_coors = search_robot_row()
paths = solve_robot_row(robot_coors)
print_map(paths)
print(f"{len(paths)} steps")
print(path_to_dir(paths))
