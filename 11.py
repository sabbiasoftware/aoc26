from typing import NamedTuple
from datetime import datetime
from time import strftime

Operation = NamedTuple(
    "Operation", (("oper", int), ("opernum", int), ("cond", int), ("condnum", int), ("fnix", int))
)

oper_dict = { "+": 0, "-": 1 }
cond_dict = { "": 0, "<": 1, ">": 2 }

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

fn_list = [ fn00, fn10, fn01, fn11, fn02, fn12 ]
fn_rev_list = [ fnrev0, fnrev1 ]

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

    return Operation(oper=oper, opernum=opernum, cond=cond, condnum=condnum, fnix=cond*2+oper)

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
    res: set[int] = [ acc ]
    for i, op in enumerate(reversed(ops)):
        print(f"Considering op {format_op(op)}")
        newres: set[int] = set()
        for a1 in res:
            print(f"  Considering target value {a1}")
            a0 = exec_op_rev2(a1, op)
            if exec_op2(a0, op) == a1:
                newres.add(a0)
                print(f"    Found (with op) {a0}")
            else:
                print(f"    Not found (with op) {a0}")
            if exec_op2(a1, op) == a1:
                newres.add(a1)
                print(f"    Found (without op) {a1}")
            else:
                print(f"    Not found (without op) {a1}")

        res = newres
        elapsed_time = datetime.now() - start_time
        print(f"{len(res)} numbers after {i}/{len(ops)} ops in {elapsed_time}")

    return res

ops = load("11_test.txt")

#a = exec_all(-315164, ops)
#print(a)

all = find_all(2026, ops)
print(f"Found {len(all)} numbers")

with open("11_out.txt", "w") as f:
    for i in sorted(list(all)):
        f.write(f"{i}\n")
