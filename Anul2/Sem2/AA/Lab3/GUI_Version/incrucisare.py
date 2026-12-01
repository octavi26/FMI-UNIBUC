def crossover(x, y, i):
    new_x = x[:i] + y[i:]
    new_y = y[:i] + x[i:]
    return new_x, new_y

if __name__ == "__main__":
    l = int(input())
    x = input()
    y = input()
    i = int(input())

    print(*crossover(x, y, i), sep="\n")