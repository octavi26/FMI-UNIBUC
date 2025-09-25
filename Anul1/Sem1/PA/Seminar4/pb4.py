def S(Siruri, n):
    L = []
    for s in Siruri: 
        if len(s) == n:
            L.append(s)
    return L

if __name__ == "__main__":
    Siruri = [ "12345", "cinci", "casa", "Ana Are Mere", "masea" ]
    n = int(input())
    print(S(Siruri, n))