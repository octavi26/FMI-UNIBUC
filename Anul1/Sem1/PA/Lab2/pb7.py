if __name__ == "__main__":

	fin = open("data.in", "r")
	n = int(fin.readline())

	mn = 100000000000
	ct = 0
	for i in range(n):
		x = int(fin.readline())
		if x < mn:
			mn = x
			ct = 0
		if x == mn:
			ct = ct + 1
	print(f"Nr min este {mn} si apare de {ct} ori")
