from typing import NamedTuple

Operation = NamedTuple(
    "Operation", (("oper", str), ("opernum", int), ("cond", str), ("condnum", int))
)


def parse_operation(s: str) -> Operation | None:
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

    oper = ss[3]

    if len(ss) == 5:
        return Operation(oper=oper, opernum=opernum, cond="", condnum=0)

    if ss[5] != "if" or ss[6] != "acc":
        return None

    if ss[7] not in ["<", ">"]:
        return None

    cond = ss[7]

    try:
        condnum = int(ss[8])
    except Exception:
        return None

    return Operation(oper=oper, opernum=opernum, cond=cond, condnum=condnum)


def exec_operation(a: int, o: Operation) -> int:
    if o.cond == "<" and a >= o.condnum:
        return a

    if o.cond == ">" and a <= o.condnum:
        return a

    if o.oper == "+":
        return o.opernum + a

    if o.oper == "-":
        return o.opernum - a

    return a


def exec_all():
    a = 2026
    with open("11.txt", "r") as f:
        while True:
            s = f.readline().strip()
            if not s:
                break
            o = parse_operation(s)
            if o is None:
                print("Cannot parse " + s)
                continue
            a = exec_operation(a, o)
    print(a)


exec_all()
