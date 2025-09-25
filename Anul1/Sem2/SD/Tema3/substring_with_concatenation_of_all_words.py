class Solution:
    def findSubstring(self, s: str, words: List[str]) -> List[int]:
        sol = []

        L = []
        Hash = {}
        Appearances = [0 for i in range(len(words) + 2)]
        f = [0 for i in range(len(words) + 2)]
        i = 1
        for word in words:
            if word not in Hash:
                Hash[word] = i
                Appearances[i] = 1
                i += 1
            else:
                Appearances[Hash[word]] += 1

        length = len(words[0])
        for i in range(0, len(s), length):
            word = s[i:i+length]
            if word in words:
                L.append(Hash[word])
            else:
                L.append(len(words) + 1)

        k = len(words)
        unique = 0
        for i in range(k):
            x = L[i]
            if f[x] == Appearances[x]:
                unique -= 1
            f[x] += 1
            if f[x] == Appearances[x]:
                unique += 1

        if unique == len(Hash):
            sol.append(0)

        for i in range(k, len(L)):
            x = L[i]
            if f[x] == Appearances[x]:
                unique -= 1
            f[x] += 1
            if f[x] == Appearances[x]:
                unique += 1

            x = L[i - k]
            if f[x] == Appearances[x]:
                unique -= 1
            f[x] -= 1
            if f[x] == Appearances[x]:
                unique += 1

            if unique == len(Hash):
                sol.append((i - k + 1) * length)

        return sol

