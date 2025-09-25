if __name__ == "__main__":
	fin = open("data.in", "r")
	list = fin.readlines()
	a = int(list[0])
	b = int(list[1])
	t1, t2 = 0, 1
	t3 = 1
	while t3 < a:
		t3 = t1 + t2
		t1 = t2
		t2 = t3
	print(t3)
