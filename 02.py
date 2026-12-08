m = {"r": 0, "o": 1, "y": 2, "g": 3, "b": 4, "v": 5}
with open("2.txt", "r") as f:
    s = f.readline().strip()
    t = [m[c] for c in s]
    print(s)
    print(t)

    d = 0
    i0 = 0
    for i1 in t:
        if i1 > i0:
            d += i1 - i0
        else:
            d += i1 - i0 + 6
        i0 = i1

    print(d)

    for k in m.keys():
        count = sum([1 for c in s if c == k])
        print(k + ": " + str(count))
