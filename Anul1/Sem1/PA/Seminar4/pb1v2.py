def Afisare(A):
    for i in range(n):
        for j in range(n):
           print(A[i][j], end=" ")
        print("\n", end="")

def Generare(n):
    A = []
    for i in range(n):
        A.append([])
        for j in range(n):
            A[i].append(0)

    for i in range(n):
        A[i][n - 1] = 1
        A[n - 1][i] = 1

    for i in range(n - 2, -1, -1):
        for j in range(n - 2, -1, -1):
            A[i][j] = A[i + 1][j] + A[i][j + 1]

    return A

if __name__ == "__main__":
    n = int(input())
    A = Generare(n)
    Afisare(A)