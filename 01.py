from operator import itemgetter

with open("1.txt", mode="r") as f:
    lines = f.readlines()
    nums = [int(line.strip()) for line in lines if line.strip() != ""]
    counts = {}
    for num in nums:
        counts.setdefault(num, 0)
        counts[num] = counts[num] + 1

    # print(sorted(counts.values()))
    countlist = sorted(counts.items(), key=itemgetter(1), reverse=True)
    print(countlist)

    print(countlist[0][0] * countlist[1][0] * countlist[2][0])
    n = len(countlist)
    print(countlist[n - 3][0] * countlist[n - 2][0] * countlist[n - 1][0])
