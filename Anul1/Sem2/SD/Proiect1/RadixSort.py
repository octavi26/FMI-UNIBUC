import time
import math

def RadixSort(v, k, b):
    if b ** k > max(v):
        return

    L = [[] for _ in range(b)]

    for x in v:
        L[(x // (b ** k)) % b].append(x)

    i = 0
    for l in L:
        for x in l:
            v[i] = x
            i += 1

    RadixSort(v, k + 1, b)

if __name__ == "__main__":
    Power = [[1] for _ in range(17)]
    for b in range(2, 17):
        for i in range(1, 32):
            Power[b].append(Power[b][i - 1] * b)

    v = [170, 45, 75, 90, 802, 24, 2, 66] * 100000
    
    start_time = time.time()
    RadixSort(v, 0, 10) 
    end_time = time.time()
    
    print(end_time - start_time)
