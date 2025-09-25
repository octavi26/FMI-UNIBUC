def towers(n, source, target, auxiliary):
    steps = []
    def solve(n, source, target, auxiliary):
        if n == 1:
            steps.append(f"Move disk 1 from {source} to {target}")
            return
        solve(n - 1, source, auxiliary, target)
        steps.append(f"Move disk {n} from {source} to {target}")
        solve(n - 1, auxiliary, target, source)
    solve(n, source, target, auxiliary)
    return steps

if __name__ == "__main__":
    fin = open("data.txt", "r")
    n = int(fin.readline())
    steps = towers(n, "A", "C", "B")
    for step in steps:
        print(step)