import queue
pq = queue.PriorityQueue()

if __name__ == "__main__":
    fin = open("data.txt", "r")
    n = int(fin.readline())
    L = [ [y for y in x.split()] for x in fin.readlines()]

    i=0
    for x in L:
        i+=1
        pq.put( [x[1], x[0], i] )

    current_spec = pq.get()
    print("S", current_spec[2], end=" ", sep="")
    while not pq.empty():
        new_spec = pq.get()
        if new_spec[1] > current_spec[0]:
            current_spec = new_spec
            print("S", current_spec[2], end=" ", sep="")