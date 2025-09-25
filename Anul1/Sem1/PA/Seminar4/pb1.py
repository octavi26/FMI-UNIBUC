def Afisare(A):
    for i in range(n):
        for j in range(i + 1):
           print(A[i][j], end=" ")
        print("\n", end="")

def Generare(n):
    A = []
    for i in range(n):
        A.append([])
        for j in range(i + 1):
            A[i].append(0)

    for i in range(n):
        A[i][0] = i + 1
        A[n - 1][i] = n - i
    
    for i in range(n-2, 0, -1):
        for j in range(1, i + 1):
            A[i][j] = A[i + 1][j] + A[i][j - 1] + A[i + 1][j - 1]

    return A

if __name__ == "__main__":
    n = int(input())
    A = Generare(n)
    Afisare(A)