class Solution:
    def isHappy(self, n: int) -> bool:
        D = {}
        D[n] = True
        n = sum([int(x)**2 for x in str(n)])
        while n not in D :
            D[n] = True
            n = sum([int(x)**2 for x in str(n)])

        return (n == 1)
        