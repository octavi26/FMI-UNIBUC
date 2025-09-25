def bkt(k):
    global sol,p
    for v in  range(sol[k-1],p-k+2):
        if p % v == 0 and v != p :
            sol[k] = v
        scrt = sum(sol[1:k+1])
        if scrt <= p:
            if scrt == p:
                print(*sol[1:k+1],sep="+")
            else:
                bkt(k+1)

p = int(input())
sol = [0] * (p+1)
sol[0] = 1
bkt(1)