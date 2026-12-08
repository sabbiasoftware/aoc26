from itertools import product


def is_match(s, t):
    lent = len(t)
    for i in range(len(s)):
        if s[i] == "?":
            continue
        if s[i] != t[i % lent]:
            return False
    return True

    # for i, c in enumerate(s):
    #     if c == "?":
    #         continue
    #     if c != t[i % len(t)]:
    #         return False
    # return True


def debug_is_match(s, t):
    m = is_match(s, t)
    print(f"{m}: {s} {t}")


def shortest_match(s, debug) -> str:
    chars = set(s)
    if "?" in chars:
        chars.remove("?")

    if len(chars) == 0:
        return "g"

    char_num = len(chars)
    code_len = len(s)
    for t_len in range(char_num, code_len + 1):
        if debug:
            print(t_len)
        for t in product(chars, repeat=t_len):
            if len(set(t)) != char_num:
                continue
            if not is_match(s, t):
                continue
            t_str = "".join(t)
            return t_str

    return "********"


def check_pattern_length(s, patlen) -> tuple[bool, str]:
    pat = ["*"] * patlen
    for i in range(len(s)):
        c = s[i]
        pi = i % patlen
        pc = pat[pi]
        # print(f"c:{c}   pi:{pi}   pc:{pc}   pat:{''.join(pat)}")
        if c == "?":
            continue
        elif pc == "*":
            pat[pi] = c
        elif c == pc:
            continue
        else:
            # print("return false")
            return (False, "")
    # print("return true")
    return (True, "".join(pat))


def shortest_match2(s) -> str:
    minpatlen = len(set(s) - {"?"})
    if minpatlen == 0:
        return "*"
    else:
        check = False
        for patlen in range(minpatlen, len(s) + 1):
            check, pat = check_pattern_length(s, patlen)
            if check:
                return pat
        if not check:
            return "#"
    return "#"


with open("04.txt", "r") as f:
    total_length = 0
    lines = f.read().splitlines()
    for s in lines:
        check = False
        # shortest = shortest_match(s, False)
        shortest2 = shortest_match2(s)
        if shortest2 == "#":
            print(f"NO MATCH??? {shortest2}")
        total_length += len(shortest2)

    print(total_length)

    bigcode = "".join(lines)
    bigt = shortest_match2(bigcode)
    # bigt = shortest_match(bigcode, True)
    print(bigt)
    print(len(bigt))

# with open("04.txt", "r") as f:
#     total_length = 0
#     lines = f.read().splitlines()
#     for s in lines:
#         t = shortest_match(s, False)
#         total_length += len(t)
#         if t[0] == "*":
#             print(f"{s} {t}")
#     print(total_length)
#
#     bigcode = "".join(lines)
#     bigt = shortest_match(bigcode, True)
#     print(bigt)
#     print(len(bigt))
