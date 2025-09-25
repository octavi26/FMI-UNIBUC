if __name__ == "__main__":
	fin = open("data.in", "r")
	L1, L2 = 0, 0
	list = fin.readlines()
	L1 = int(list[0])
	L2 = int(list[1])
	print(L1, L2)
	d = 1
	for i in range(1, min(L1, L2) + 1):
		if L1 % i == 0 and L2 % i == 0:
			d = i
	sol = L1 * L2 // d // d
	print(f"{sol} placi cu latura de {d}cm")
