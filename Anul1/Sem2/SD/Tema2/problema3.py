# Solutia Problemei:
#
# Algoritmul parcurge prima jumatate a listei iar pentru fiecare element insereaza dupa
# acesta ultimul element din lista dupa care il sterge de la final, memorand mereu adresa
# ultimului
#
# Complexitae timp: O(N^2) -> Se fac N pasi iar la fiecare pas se efectueaza o stergere
#                             care mai costa inca N pasi

head = None
tail = None
length = 0

#############################################################################
# Node of a doubly linked list                                             ##
class Node:                                                                ##
    def __init__(self, next=None, prev=None, data=None):                   ##
        # reference to next node in DLL                                    ##
        self.next = next                                                   ##
        # reference to previous node in DLL                                ##
        self.prev = prev                                                   ##
        self.data = data                                                   ##
                                                                           ##
def insert_at_beginning(data):                                             ##
    global length                                                          ##
    global head                                                            ##
    global tail                                                            ##
    length += 1                                                            ##
    new_node = Node(data)                                                  ##
    new_node.data = data                                                   ##
    new_node.next = head                                                   ##
    head = new_node                                                        ##
    if length == 1:                                                        ##
        tail = head                                                        ##
                                                                           ##
def insert_after_node(node, data):                                         ##
    global length                                                          ##
    global head                                                            ##
    global tail                                                            ##
    length += 1                                                            ##
    if node is None:                                                       ##
        print("Error: The given node is None")                             ##
        return                                                             ##
                                                                           ##
    new_node = Node(data)                                                  ##
    new_node.data = data                                                   ##
    new_node.next = node.next                                              ##
    node.next = new_node                                                   ##
                                                                           ##
    if node == tail:                                                       ##
        tail = new_node                                                    ##
                                                                           ##
def display():                                                             ##
    global length                                                          ##
    global head                                                            ##
    global tail                                                            ##
    current = head                                                         ##
    for pippo in range(length):                                            ##
        print(current.data, end=" -> ")                                    ##
        current = current.next                                             ##
    print("None")                                                          ##
                                                                           ##
def delete_at_pointer(node):                                               ##
    global head                                                            ##
    global tail                                                            ##
    global length                                                          ##
    length -= 1                                                            ##
                                                                           ##
    if length == 0:                                                        ##
        del node                                                           ##
        head = None                                                        ##
        tail = None                                                        ##
        return                                                             ##
                                                                           ##
    if node == head:                                                       ##
        head = node.next                                                   ##
        del node                                                           ##
        return                                                             ##
                                                                           ##
    prev_node = head                                                       ##
    while prev_node.next != node:                                          ##
        prev_node = prev_node.next                                         ##
    prev_node.next = node.next                                             ##
    if tail == node:                                                       ##
        tail = prev_node                                                   ##
    del node                                                               ##
                                                                           ##
#############################################################################

if __name__ == "__main__":
    insert_at_beginning(5)
    insert_at_beginning(4)
    insert_at_beginning(3)
    insert_at_beginning(2)
    insert_at_beginning(1)
    display()
    
    current = head
    for pippo in range(length // 2):
        nextNode = current.next
        insert_after_node(current, tail.data)
        delete_at_pointer(tail)
        current = nextNode

    display()
