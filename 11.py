from typing import NamedTuple
from datetime import datetime, timedelta
from itertools import combinations

Operation = NamedTuple(
    "Operation",
    (("oper", int), ("opernum", int), ("cond", int), ("condnum", int), ("fnix", int)),
)

oper_dict = {"+": 0, "-": 1}
cond_dict = {"": 0, "<": 1, ">": 2}
MAX = (1 << 62) - 1
MIN = -(1 << 62)


def fn00(a: int, opernum: int, condnum: int) -> int:
    return opernum + a


def fn10(a: int, opernum: int, condnum: int) -> int:
    return opernum - a


def fn01(a: int, opernum: int, condnum: int) -> int:
    return opernum + a if a < condnum else a


def fn11(a: int, opernum: int, condnum: int) -> int:
    return opernum - a if a < condnum else a


def fn02(a: int, opernum: int, condnum: int) -> int:
    return opernum + a if a > condnum else a


def fn12(a: int, opernum: int, condnum: int) -> int:
    return opernum - a if a > condnum else a


def fnrev0(a: int, opernum: int) -> int:
    return a - opernum


def fnrev1(a: int, opernum: int) -> int:
    return opernum - a


fn_list = [fn00, fn10, fn01, fn11, fn02, fn12]
fn_rev_list = [fnrev0, fnrev1]


def parse_op(s: str) -> Operation | None:
    ss = s.split(" ")
    if ss[0] != "acc" or ss[1] != "=":
        return None

    i = 2 if ss[4] == "acc" else 4

    try:
        opernum = int(ss[i])
    except Exception:
        return None

    if ss[3] not in ["+", "-"]:
        return None

    oper = oper_dict[ss[3]]

    if len(ss) == 5:
        return Operation(oper=oper, opernum=opernum, cond=0, condnum=0, fnix=oper)

    if ss[5] != "if" or ss[6] != "acc":
        return None

    if ss[7] not in ["<", ">"]:
        return None

    cond = cond_dict[ss[7]]

    try:
        condnum = int(ss[8])
    except Exception:
        return None

    return Operation(
        oper=oper, opernum=opernum, cond=cond, condnum=condnum, fnix=cond * 2 + oper
    )


def format_op(op: Operation) -> str:
    s = "acc = "
    s += f"acc + {op.opernum}" if op.oper == 0 else f"{op.opernum} - acc"
    if op.cond == 0:
        return s
    s += f" if acc {'<' if op.cond == 1 else '>'} {op.condnum}"
    return s


# execute operation
def exec_op(a: int, op: Operation) -> int:
    if op.cond == 0 and a >= op.condnum:
        return a

    if op.cond == 1 and a <= op.condnum:
        return a

    if op.oper == 0:
        return op.opernum + a

    if op.oper == 1:
        return op.opernum - a

    return a


def exec_op2(a: int, op: Operation) -> int:
    return fn_list[op.fnix](a, op.opernum, op.condnum)


# reverse execute operation, ignoring condition
def exec_op_rev(a: int, op: Operation) -> int:
    if op.oper == 0:
        return a - op.opernum

    if op.oper == 1:
        return op.opernum - a

    return a


# reverse execute operation, ignoring condition
def exec_op_rev2(a: int, op: Operation) -> int:
    return fn_rev_list[op.oper](a, op.opernum)


Interval = NamedTuple("Interval", [("start", int), ("stop", int)])


def int_from_num(n: int) -> Interval:
    return Interval(n, n + 1)


def int_from_cond(cond: int, condnum: int) -> Interval | None:
    if cond == 1:
        # acc < condnum
        return Interval(MIN, condnum)
    if cond == 2:
        # acc > condnum
        return Interval(condnum + 1, MAX)
    return None


def int_from_cond_not(cond: int, condnum: int) -> Interval | None:
    if cond == 1:
        # not acc < condnum = acc >= condnum
        return Interval(condnum, MAX)
    if cond == 2:
        # not acc > condnum = acc <= condnum
        return Interval(MIN, condnum + 1)
    return None


def int_add(i: Interval, n: int) -> Interval:
    return Interval(i.start + n, i.stop + n)


def int_sub(i: Interval, n: int) -> Interval:
    return Interval(i.start - n, i.stop - n)


def int_sub_from(i: Interval, n: int) -> Interval:
    return Interval(n - i.stop + 1, n - i.start + 1)


def int_intersect(i1: Interval, i2: Interval) -> Interval | None:
    start = max(i1.start, i2.start)
    stop = min(i1.stop, i2.stop)
    return Interval(start, stop) if start < stop else None


def int_merge(i1: Interval, i2: Interval) -> Interval | None:
    if i1.stop != i2.start and int_intersect(i1, i2) is None:
        return None
    start = min(i1.start, i2.start)
    stop = max(i1.stop, i2.stop)
    return Interval(start, stop)


def int_exec_rev(i: Interval, op: Operation) -> Interval | None:
    return int_sub(i, op.opernum) if op.oper == 0 else int_sub_from(i, op.opernum)


def int_merge_all2(ints: dict[int, int]):
    start1 = None
    start2 = None
    stop2 = None
    while True:
        for start, stop in ints.items():
            if stop in ints.keys():
                start1 = start
                start2 = stop
                stop2 = ints[start2]
                break
        if start1 is None or start2 is None or stop2 is None:
            return
        ints.pop(start2)
        ints[start1] = stop2
        start1 = None
        start2 = None
        stop2 = None


merge_time_delta = timedelta()
merge_count = 0
merge_neighbor_count = 0


def int_merge_all(ints: set[Interval]) -> set[Interval]:
    global merge_time_delta, merge_count, merge_neighbor_count

    start_time = datetime.now()
    count = len(ints)

    merged = None
    # print("Merge start: " + str(ints))
    while True:
        ints_list = list(ints)
        for j1 in range(len(ints_list)):
            for j2 in range(j1):
                # print(f"j1 {j1}, j2 {j2}")
                i1 = ints_list[j1]
                i2 = ints_list[j2]
                # for i1 in ints:
                #     for i2 in ints:
                #         if i1 != i2:
                merged = int_merge(i1, i2)
                if merged is not None:
                    # print(f"{i1} + {i2} = {merged}")
                    ints.remove(i1)
                    ints.remove(i2)
                    ints.add(merged)
                    if i1.stop == i2.start or i2.start == i1.stop:
                        merge_neighbor_count += 1
                    # i1_to_merge = i1
                    # i2_to_merge = i2
                    break
            if merged is not None:
                break

        if merged is None:
            break

        merged = None

        # if merged is not None:
        #     if i1_to_merge is not None:
        #         ints.remove(i1_to_merge)
        #     if i2_to_merge is not None:
        #         ints.remove(i2_to_merge)
        #     ints.add(merged)
        #     i1_to_merge = None
        #     i2_to_merge = None
        #     merged = None
        # else:
        #     break

    # print("Merge end: " + str(ints))
    merge_time_delta += datetime.now() - start_time
    merge_count += count - len(ints)
    print(
        f"{merge_count} merges in {merge_time_delta}, {merge_neighbor_count} neighbor merges"
    )

    return ints


def num_count(ints: set[Interval]) -> int:
    return sum([i.stop - i.start for i in ints])


def num_count2(ints: dict[int, int]) -> int:
    return sum([stop - start for start, stop in ints.items()])


def load(fn: str) -> list[Operation]:
    ops: list[Operation] = []
    with open(fn, "r") as f:
        while True:
            s = f.readline().strip()
            if not s:
                return ops
            op = parse_op(s)
            if op is None:
                print("Cannot parse " + s)
                continue
            ops.append(op)


def exec_all(acc: int, ops: list[Operation]) -> int:
    a = acc
    for op in ops:
        a = exec_op2(a, op)
    return a


def find_all(acc: int, ops: list[Operation]) -> set[int]:
    start_time = datetime.now()
    res: set[int] = {acc}
    for i, op in enumerate(reversed(ops)):
        print(f"Considering op {format_op(op)}")
        newres: set[int] = set()
        for a1 in res:
            # print(f"  Considering target value {a1}")
            a0 = exec_op_rev2(a1, op)
            if exec_op2(a0, op) == a1:
                newres.add(a0)
                # print(f"    Found (with op) {a0}")
            # else:
            # print(f"    Not found (with op) {a0}")
            if exec_op2(a1, op) == a1:
                newres.add(a1)
                # print(f"    Found (without op) {a1}")
            # else:
            # print(f"    Not found (without op) {a1}")

        res = newres
        elapsed_time = datetime.now() - start_time
        print(f"{len(res)} numbers after {i}/{len(ops)} ops in {elapsed_time}")
        print(res)

    return res


def find_all2(acc: int, ops: list[Operation]) -> dict[int, int]:
    start_time = datetime.now()
    ints: dict[int, int] = {acc: acc + 1}
    for opi, op in enumerate(reversed(ops)):
        # print(f"Intervals merged {ints}")
        # print(f"Considering op {format_op(op)}")
        newints: dict[int, int] = {}
        for start, stop in ints.items():
            i = Interval(start, stop)
            # without condition
            if op.cond == 0:
                i1a = int_exec_rev(i, op)
                if i1a is not None:
                    newints[i1a.start] = i1a.stop
                    # newints.add(i1a)
                # print(f"  Added (no cond) {i1a}")
                continue

            # with condition, condition false
            i1a = int_from_cond_not(op.cond, op.condnum)
            if i1a is not None:
                i1b = int_intersect(i, i1a)
                if i1b is not None:
                    newints[i1b.start] = i1b.stop
                    # newints.add(i1b)
                    # print(f"  Added (cond false) {i1b}")

            # with condition, condition true
            i2a = int_exec_rev(i, op)
            if i2a is not None:
                i2b = int_from_cond(op.cond, op.condnum)
                if i2b is not None:
                    i2c = int_intersect(i2a, i2b)
                    if i2c is not None:
                        newints[i2c.start] = i2c.stop
                        # newints.add(i2c)
                        # print(f"  Added (cond true) {i2c}")
        # print(f"Intervals before merge {newints}")
        int_merge_all2(newints)
        ints = newints
        print(
            f"Found {num_count2(ints)} numbers in {len(ints)} intervals after op {opi} in {datetime.now() - start_time}"
        )
    return ints


ops = load("11.txt")

# a = exec_all(-315164, ops)
# print(a)

all = find_all2(2026, ops)
print(f"Found {num_count2(all)} numbers")

with open("11_out.txt", "w") as f:
    for i in sorted(list(all)):
        f.write(f"{i}\n")
