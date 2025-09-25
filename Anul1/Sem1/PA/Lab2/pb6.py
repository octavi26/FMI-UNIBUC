if __name__ == "__main__":

	fin = open("data.in", "r")
	n = int(fin.readline())

	f1 = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	f2 = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	while(n > 0):
		f1[n % 10] = f1[n % 10] + 1
		f2[n % 10] = f2[n % 10] + 1
		n = n // 10

	a, b = 0, 0
	for i in range(9, -1, -1):
		while f1[i] > 0:
			a = a * 10 + i
			f1[i] = f1[i] - 1
	print(a, end=" ")

	if f2[0] > 0:
		for i in range(1, 10):
			if f2[i] > 0:
				b = i
				f2[i] = f2[i] - 1
				break
	for i in range(10):
		while f2[i] > 0:
			b = b * 10 + i
			f2[i] = f2[i] - 1
	print(b)
