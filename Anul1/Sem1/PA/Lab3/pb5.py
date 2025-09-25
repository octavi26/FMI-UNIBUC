if __name__ == "__main__":
	fin = open("data.in", "r")

	prop = fin.readline().rstrip() + " "
	s = fin.readline().rstrip()
	t = fin.readline().rstrip()

	rez = ""
	lastpos = -len(t)
	pos = prop.find(t)
	while pos != -1:
		if prop[pos - 1] == " " and prop[pos + len(t)] == " ":
			rez = rez + prop[lastpos + len(t):pos] + s
		else:
			rez = rez + prop[lastpos + len(t):pos] + t
		lastpos = pos
		pos = prop.find(t, lastpos + 1)
	rez = rez + prop[lastpos + len(t):]

	print (rez)
	fin.close()

