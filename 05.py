# from itertools import product


def b0(s: str) -> str:
    return s.replace("0", "7")


def b1(s: str) -> str:
    return str(int(s) * 7)


def b2(s: str) -> str:
    return s.replace("1", "9")


def b3(s: str) -> str:
    return str(int(s) * 6)


def b4(s: str) -> str:
    return s + "1"


def b5(s: str) -> str:
    return s + "6"


def b6(s: str) -> str:
    return str(int(s) // 3)


def b7(s: str) -> str:
    if len(s) == 1:
        return "0"
    else:
        return s[:-1]


def b8(s: str) -> str:
    return oct(int(s))[2:]


buttons = [b0, b1, b2, b3, b4, b5, b6, b7, b8]

nums = set()

for button0 in buttons:
    for button1 in buttons:
        for button2 in buttons:
            s = "0"
            s = button0(s)
            s = button1(s)
            s = button2(s)
            n = int(s)
            nums.add(n)

print(nums)

print(sum(nums))


numsall: set[int] = set()
newnums: set[int] = set({0})
while len(newnums) > 0:
    numsall = numsall.union(newnums)
    newnums.clear()
    for num in numsall:
        for button in buttons:
            newnum = int(button(str(num)))
            if newnum < 10000 and newnum not in numsall:
                newnums.add(newnum)

print(numsall)

print(sum(numsall))
