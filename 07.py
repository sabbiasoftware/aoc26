from collections import namedtuple

Ins = namedtuple("Ins", ["loc0", "type", "x", "y", "loc1", "loc2"])


def parse_coors(s: str) -> tuple[int, int]:
    words = s.split(",")
    return int(words[0]), int(words[1])


def parse_instruction(s: str) -> Ins:
    words = s.split(" ")
    loc0 = words[0]

    type, x, y, loc1, loc2 = None, None, None, None, None

    if "is at" in s:
        type = "@"
        x, y = parse_coors(words[3])
    elif "from" in s:
        type = "+"
        x, y = parse_coors(words[2])
        loc1 = words[4]
    elif "between" in s:
        type = "/"
        loc1 = words[3]
        loc2 = words[5]
    else:
        print("Cannot parse: " + s)

    return Ins(loc0, type, x, y, loc1, loc2)


allins: list[Ins] = []


def ins_exists(loc) -> bool:
    for i in allins:
        if i.loc0 == loc:
            return True
    return False


def ins_first(loc) -> Ins | None:
    for i in allins:
        if i.loc0 == loc:
            return i
    return None


def ins_all(loc) -> list[Ins]:
    return [i for i in allins if i.loc0 == loc]


def load():
    global allins

    with open("07.txt", "r") as f:
        for s in f.read().splitlines():
            i = parse_instruction(s)
            allins.append(i)


def infer():
    global allins

    baseinsnum = len(allins)

    newallins: list[Ins] = []

    while True:
        for i in allins:
            if i.loc1 is not None and not ins_exists(i.loc1):
                # print("Infer: " + i.loc1)
                if i.type == "+":
                    newallins.append(Ins(i.loc1, "+", -1 * i.x, -1 * i.y, i.loc0, None))
                elif i.type == "/":
                    newallins.append(Ins(i.loc1, ">", None, None, i.loc2, i.loc0))
            if i.loc2 is not None and not ins_exists(i.loc2):
                # print("Infer: " + i.loc2)
                if i.type == "/":
                    newallins.append(Ins(i.loc2, ">", None, None, i.loc1, i.loc0))

        if len(newallins) == 0:
            break

        allins.extend(newallins)

        newallins.clear()

    allinsnum = len(allins)
    print(
        f"{baseinsnum} base + {allinsnum - baseinsnum} inferred = {allinsnum} total instructions"
    )


def scan():
    global allins

    missing_ins: dict[str, int] = {}

    for i in allins:
        if i.loc1 is not None and i.loc1 not in allins:
            missing_ins[i.loc1] = missing_ins.setdefault(i.loc1, 0) + 1
        if i.loc2 is not None and i.loc2 not in allins:
            missing_ins[i.loc2] = missing_ins.setdefault(i.loc2, 0) + 1

    print("Missing instructions:")

    for i in missing_ins.keys():
        print(f"{i} ({missing_ins[i]} refs)")

    # for i in allins.values():
    #     if i.loc1 == "DW" or i.loc2 == "DW":
    #         print(i)
    #     if i.loc0 == i.loc1 or i.loc0 == i.loc2:
    #         print("Self reference: " + str(i))


def print_ref(s):
    global allins

    print("### Search refs begin")

    if ins_exists(s):
        print(ins_first(s))

    for i in allins:
        if i.loc1 == s or i.loc2 == s:
            print(i)

    print("### Search refs end")


def calc(s) -> tuple[int, int]:
    global allins

    print("Calc " + s)

    i = ins_first(s)
    if i is None:
        return -1, -1

    if i.type == "@":
        return i.x, i.y
    elif i.type == "+":
        x, y = calc(i.loc1)
        return i.x + x, i.y + y
    elif i.type == "/":
        x1, y1 = calc(i.loc1)
        x2, y2 = calc(i.loc2)
        return (x1 + x2) // 2, (y1 + y2) // 2
    elif i.type == ">":
        x1, y1 = calc(i.loc1)
        x2, y2 = calc(i.loc2)
        return 2 * x2 - x1, 2 * y2 - y1
    return -1, -1


coors: dict[str, tuple[int, int]] = {}


def calc2(s) -> tuple[int, int]:
    global coors

    while s not in coors.keys():
        print(len(coors.keys()))
        for i in allins:
            if i.loc0 not in coors.keys():  # hasn't been found
                if i.type == "@":
                    coors[i.loc0] = (i.x, i.y)
                elif i.type == "+" and i.loc1 in coors.keys():
                    coors[i.loc0] = (coors[i.loc1][0] + i.x, coors[i.loc1][1] + i.y)
                elif (
                    i.type == "/" and i.loc1 in coors.keys() and i.loc2 in coors.keys()
                ):
                    x = (coors[i.loc1][0] + coors[i.loc2][0]) // 2
                    y = (coors[i.loc1][1] + coors[i.loc2][1]) // 2
                    coors[i.loc0] = x, y
                elif (
                    i.type == ">" and i.loc1 in coors.keys() and i.loc2 in coors.keys()
                ):
                    x1 = coors[i.loc1][0]
                    y1 = coors[i.loc1][1]
                    x2 = coors[i.loc2][0]
                    y2 = coors[i.loc2][1]
                    x = x2 + (x2 - x1)
                    y = y2 + (y2 - y1)
                    coors[i.loc0] = (x, y)
    return coors[s]


def scan_coors():
    global coors

    # Brutus forcus
    for loc1 in coors.keys():
        for loc2 in coors.keys():
            if loc1 != loc2 and coors[loc1] == coors[loc2]:
                print(f"coors[{loc1}] == coors[{loc2}] == {coors[loc1]}")


def infer2():
    global allins
    global coors

    # Brutus forcus
    for loc1 in coors.keys():
        for loc2 in coors.keys():
            if loc1 != loc2 and coors[loc1] == coors[loc2]:
                # found 2 locations with same coordinates
                newallins: list[Ins] = []

                for i in allins:
                    if i.loc0 == loc1:
                        newins = Ins(loc2, i.type, i.x, i.y, i.loc1, i.loc2)
                        print(f"{loc1}={loc2}={coors[loc1]} extending {i} to {newins}")
                        if newins not in allins:
                            newallins.append(newins)

                    if i.loc0 == loc2:
                        newins = Ins(loc1, i.type, i.x, i.y, i.loc1, i.loc2)
                        print(f"{loc1}={loc2}={coors[loc1]} extending {i} to {newins}")
                        if newins not in allins:
                            newallins.append(newins)

                    if i.loc1 is not None and i.loc1 == loc1:
                        newins = Ins(i.loc0, i.type, i.x, i.y, loc2, i.loc2)
                        print(f"{loc1}={loc2}={coors[loc1]} extending {i} to {newins}")
                        if newins not in allins:
                            newallins.append(newins)

                    if i.loc2 is not None and i.loc2 == loc1:
                        newins = Ins(i.loc0, i.type, i.x, i.y, i.loc1, loc2)
                        print(f"{loc1}={loc2}={coors[loc1]} extending {i} to {newins}")
                        if newins not in allins:
                            newallins.append(newins)

                    if i.loc1 is not None and i.loc1 == loc2:
                        newins = Ins(i.loc0, i.type, i.x, i.y, loc1, i.loc2)
                        print(f"{loc1}={loc2}={coors[loc1]} extending {i} to {newins}")
                        if newins not in allins:
                            newallins.append(newins)

                    if i.loc2 is not None and i.loc2 == loc2:
                        newins = Ins(i.loc0, i.type, i.x, i.y, i.loc1, loc1)
                        print(f"{loc1}={loc2}={coors[loc1]} extending {i} to {newins}")
                        if newins not in allins:
                            newallins.append(newins)

                allins.extend(newallins)


load()
# print_ref("N")
# print_ref("BNBVKK")
# scan()
infer()
scan_coors()
print(calc2("SHOVEL"))
infer2()
infer()
# print(ins_all("N"))
# scan()
print(calc2("X"))
