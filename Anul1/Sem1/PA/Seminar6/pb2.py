def cb(x):
    st = 0
    dr = len(L) - 1
    pos = -1
    while st <= dr:
        mid = (st + dr) // 2
        if L[mid] <= x:
            pos = mid
            st = mid + 1
        else:
            dr = mid - 1 
    
    return pos

if __name__ == "__main__":
    fin = open("data.txt", "r")
    n = int(fin.readline())
    L = [int(x) for x in fin.readline().split()]
    print(cb(n) - cb(n - 1))