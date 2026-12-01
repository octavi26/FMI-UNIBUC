import math

a = 0
b = 1
p = 1
d = 0.06
l = 4

def TO(x):
    n = math.floor((x - a) / d)

    binary = ""
    temp_n = n

    while temp_n > 0:
        binary = str(temp_n % 2) + binary
        temp_n //= 2

    return binary.zfill(l)


def FROM(binary):
    n = 0

    for i in range(l):
        digit = int(binary[l - 1 - i])
        n += digit * (2 ** i)

    return a + n * d

if __name__ == '__main__':
    a, b = [int(x) for x in input().strip().split()]
    p = int(input())
    l = math.ceil( math.log2((b - a) * 10**p) )
    d = (b - a) / 2**l

    q = int(input())

    while q:
        q -= 1
        task = input()
        if task == "TO":
            x = float(input())
            print(TO(x))
        if task == "FROM":
            binary = input()
            print(FROM(binary))