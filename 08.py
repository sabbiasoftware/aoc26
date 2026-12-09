def get_string(seed: str, minlength: int) -> str:
    s = seed
    i = 1
    while len(s) <= minlength:
        print(f"[{i - 1:2}:{2 * i - 1:2}] {s}")
        s = s + s[i - 1 : 2 * i - 1][::-1]
        i += 1
    return s


# calculate which cycle and which position of cycle added character at pos i
def get_cycle(seed_len: int, i: int) -> tuple[int, int]:
    n = seed_len
    j = 1
    while n <= i:
        n += j
        j += 1
    j -= 1
    n -= j
    return j, i - n


def step_back(seed_len: int, i: int) -> int:
    cycle, pos = get_cycle(seed_len, i)
    return 2 * (cycle - 1) - pos


def step_back_all(seed_len: int, i: int) -> int:
    j = i
    while j >= seed_len:
        j = step_back(seed_len, j)
    return j


for i in range(40):
    print(f"{i} brought to you by cycle {get_cycle(5, i)}")

for i in range(20, 51):
    print(f"{i:2} -> {step_back(5, i)}")


s = "spwrnjck"
i = 100000000000000 + 1680 - 1
for i in range(i, i + 16):
    print(s[step_back_all(len(s), i)], end="")
print("")


# p = s[59:67]
#
# s = get_string("spwrnjck", 68)
# p = s[1679:1695]

# print(p)

# s = get_string("abcde", 68)
