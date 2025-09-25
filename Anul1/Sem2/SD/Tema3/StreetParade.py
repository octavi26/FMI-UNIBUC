if __name__ == "__main__":
    Stack = []
    n = int(input())
    while n != 0:
        L = [int(x)  for x in input().split()]

        k = 1
        while len(L) > 0:
            x = L[0]
            L = L[1:]

            if x == k:
                k += 1
                while len(Stack) > 0 and Stack[-1] == k:
                    k += 1
                    Stack.pop()
            else:
                Stack.append(x)

        if len(Stack) > 0:
            print("no")
        else:
            print("yes")

        n = int(input())
