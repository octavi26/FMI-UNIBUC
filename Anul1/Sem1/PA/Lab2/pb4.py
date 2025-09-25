if __name__ == "__main__":
	fin = open("data.in", "r")
	list = fin.readlines()
	a, b = int(list[0]), int(list[1])
	if a > b:
		a, b = b, a
	for i in range(1, a):
		if i % 5 == 0:
			print(i)
	print("pauza")
	for i in range(b + 1, 100):
		if i % 5 == 0:
			print(i)
