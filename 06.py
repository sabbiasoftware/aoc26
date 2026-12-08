from colorama import Fore, Back, Style

edges: dict[int, set[int]] = {}
vertices = [[-1 for _ in range(41)] for _ in range(41)]


def load():
    global edges

    with open("06.txt", "r") as f:
        for line in f.read().splitlines():
            l1 = line.split("-")
            v0 = int(l1[0])
            l2 = l1[1].split(",")
            vs = set([int(vstr) for vstr in l2])
            if v0 not in edges:
                edges[v0] = vs
            else:
                edges[v0] = edges[v0] | vs

            for v in vs:
                if v not in edges:
                    edges[v] = set({v0})
                else:
                    edges[v].add(v0)


def remove_vertex(v0):
    global edges

    if v0 in edges.keys():
        edges.pop(v0)

    for v in edges.keys():
        if v0 in edges[v]:
            edges[v].remove(v0)


def strip():
    global edges

    vertices_to_remove = set()

    for v in edges.keys():
        if len(edges[v]) < 4:
            vertices_to_remove.add(v)

    for v in vertices_to_remove:
        remove_vertex(v)


def print_edge_counts():
    global edges

    edgecounts = {}

    for v0 in edges.keys():
        edgecount = len(edges[v0])
        if edgecount not in edgecounts:
            edgecounts[edgecount] = 1
        else:
            edgecounts[edgecount] = edgecounts[edgecount] + 1
    print(edgecounts)


def is_corner(v0):
    return len(edges[v0]) == 2


def is_edge(v0):
    return len(edges[v0]) == 3


def is_inner(v0):
    return len(edges[v0]) == 4


def construct():
    global edges
    global vertices

    topleft = -1
    for v0 in edges.keys():
        if is_corner(v0):
            topleft = v0
            break

    for cycle in range(20):
        x = cycle
        dx = 1
        y = cycle
        dy = 0

        vertices[y][x] = topleft

        u = topleft
        v = -1
        if cycle == 0:
            v = edges[u].pop()
            edges[u].add(v)
        else:
            # need to do before strip
            for w in edges[u]:
                if vertices[y - 1][x + 1] in edges[w]:
                    v = w
        if v == -1:
            print("doh")

        while True:
            x += dx
            y += dy

            if x == 40 - cycle and dx == 1:
                dx = 0
                dy = 1

            if y == 40 - cycle and dy == 1:
                dx = -1
                dy = 0

            if x == 0 and dx == -1:
                dx = 0
                dy = -1

            if y == 0 and dy == -1:
                dx = 1
                dy = 0
                break

            vertices[y][x] = v

            # find next vertex
            for w in edges[v]:
                if w == u:
                    continue  # don't go back
                elif is_inner(w):
                    continue  # don't go inside
                else:
                    u = v
                    v = w
                    break

        # search next top left
        newtopleft = -1
        for v in edges.keys():
            if v != topleft and edges[topleft].issubset(edges[v]):
                newtopleft = v

        topleft = newtopleft
        # print(f"newtopleft: {newtopleft} -> {edges[newtopleft]}")
        strip()


def construct2():
    global edges
    global vertices

    vertices[0][0] = 927
    vertices[0][1] = 1581
    vertices_in_place: set[int] = {vertices[0][0], vertices[0][1]}

    for y in range(len(vertices)):
        for x in range(len(vertices[y])):
            if vertices[y][x] != -1:
                continue

            n = 0
            e: set[int] = set()
            if x > 0:
                n += 1
                if vertices[y][x - 1] != -1:
                    e.add(vertices[y][x - 1])
            if x < len(vertices[y]) - 1:
                n += 1
                if vertices[y][x + 1] != -1:
                    e.add(vertices[y][x + 1])
            if y > 0:
                n += 1
                if vertices[y - 1][x] != -1:
                    e.add(vertices[y - 1][x])
            if y < len(vertices) - 1:
                n += 1
                if vertices[y + 1][x] != -1:
                    e.add(vertices[y + 1][x])
            for v in edges.keys():
                if (
                    len(edges[v]) == n
                    and e.issubset(edges[v])
                    and v not in vertices_in_place
                ):
                    vertices[y][x] = v
                    vertices_in_place.add(v)
                    break


def print_vertices():
    global vertices
    for rows in reversed(vertices):
        for v in rows:
            if v <= 3 or v == 2026:
                print(f" {Back.YELLOW + Fore.BLACK}{v:4}{Style.RESET_ALL}", end="")
            else:
                print(f"{v:5}", end="")
        print()


load()

# while len(edges) > 1:
#     print_edge_counts()
#     strip()
# print(edges)

# for v in [950, 551, 1176, 1648, 116, 440, 927, 1581, 742, 530, 1127, 1362]:
#     print(f"{v} -> {edges[v]}")

construct2()
print_vertices()
