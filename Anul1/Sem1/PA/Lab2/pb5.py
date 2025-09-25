if __name__ == "__main__":

	fin = open("data.in", "r")
	n = int(fin.readline())
	
	for i in range(1, n+1):
		for j in range(1, i+1):
			print(j, end=" ")
		print("")
