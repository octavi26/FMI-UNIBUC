if __name__ == "__main__":
	fin = open("data.in", "r")

	prop = fin.readline().rstrip()
	s = fin.readline().rstrip()
	t = fin.readline().rstrip()

	rez = ""
	lastpos = -len(t)
	pos = prop.find(t)
	while pos != -1:
		rez = rez + prop[lastpos + len(t):pos] + s
		lastpos = pos
		pos = prop.find(t, lastpos + 1)
	rez = rez + prop[lastpos + len(t):]

	print (rez)
	fin.close()
