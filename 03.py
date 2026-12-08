def get(s, x, y):
    if len(s) <= y:
        return None
    if len(s[y]) <= x:
        return None
    return s[y][x]


with open("03.txt", "r") as f:
    tc = 0
    s = f.readlines()
    for y0 in range(len(s) - 1):
        for x0 in range(len(s[y0]) - 1):
            if get(s, x0, y0) == "#":
                for x1 in range(x0 + 1, len(s[y0])):
                    if get(s, x1, y0) == "#":
                        a = x1 - x0
                        if get(s, x0, y0 + a) == "#" and get(s, x1, y0 + a) == "#":
                            tc += 1
    print(tc)

with open("03.txt", "r") as f:
    tc = 0
    s = f.readlines()
    for y0 in range(len(s) - 1):
        for y1 in range(y0 + 1, len(s)):
            for x0 in range(len(s[y0]) - 1):
                a = y1 - y0
                x1 = x0 + a
                for b in range(a):
                    if (
                        get(s, x0 + b, y0) == "#"
                        and get(s, x1, y0 + b) == "#"
                        and get(s, x1 - b, y1) == "#"
                        and get(s, x0, y1 - b) == "#"
                    ):
                        tc += 1
    print(tc)
