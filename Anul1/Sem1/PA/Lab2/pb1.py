if __name__ == "__main__":
	fin = open("data.in", "r")
	n = int(fin.read())
	copy = n
	inv = int(0)
	while n > 0:
		inv = inv * 10 + (n % 10)
		n = n // 10
	if copy == inv:
		print(f"palindrom {inv}")
	else:
		print(f"nepalindrom {inv}")
