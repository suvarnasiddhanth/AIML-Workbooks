# Implement a singly linked list with
# insert at beginning,
# insert at end,
# insert at a given position, 
# delete by value,
# search, and 
# display. 
# Then add a method to reverse the list in place.
class Node():
    def __init__(self, value = None):
        self.data = value
        self.next = None
class SinglyLinkedList():
    def __init__(self):
        self.head = None
        self.tail = None
    def insert_at_beginning(self, uservalue):
        new = Node(uservalue)
        new.next = self.head
        self.head = new
        if not self.tail: self.tail = new
    def insert_at_end(self, uservalue):
        new = Node(uservalue)
        if not self.head:
            self.head = new
        else:
            self.tail.next = new
        self.tail = new
    def insert_after_node(self, nodeloc: Node, uservalue):
        if nodeloc:
            new = Node(uservalue)
            new.next = nodeloc.next
            nodeloc.next = new
            if self.tail == nodeloc:
                self.tail = new
        else:
            self.insert_at_beginning(uservalue)
    def traverse(self, searchvalue):
        cur = self.head
        pos = 0
        prev = None
        while cur and cur.data != searchvalue:
            prev = cur
            cur = cur.next
            pos += 1
        if not cur: print("Search value not found.")
        return cur, pos, prev
    def traverse_pos(self, searchpos):
        cur = self.head
        prev = None
        pos = 0
        while cur and pos != searchpos:
            prev = cur
            cur = cur.next
            pos += 1
        if not cur: print("Position not found.")
        return cur, prev
    def insert_at_pos(self, searchpos, uservalue):
        if searchpos < 0:
            print("Invalid position.")
            return
        if searchpos == 0:
            self.insert_at_beginning(uservalue)
            return
        pos_node, prevnode = self.traverse_pos(searchpos)
        if prevnode is None:
            print("Position not found.")
            return
        self.insert_after_node(prevnode, uservalue)
    def search(self, searchvalue):
        searchnode, pos, prevnode = self.traverse(searchvalue)
        if searchnode:print("Node found at", pos)
    def delete_node(self, node, prevnode):
        if not prevnode:
            self.head = node.next
        else:
            prevnode.next = node.next
        if self.tail == node: self.tail = prevnode
    def delete(self, uservalue):
        searchnode, pos, prevnode = self.traverse(uservalue)
        if searchnode:
            self.delete_node(searchnode, prevnode)
            print("Value", uservalue, "deleted from index", pos)
    def display(self):
        cur = self.head
        while cur:
            print(cur.data, end=" -> ")
            cur = cur.next
        print("End List")
    def reverse(self):
        prev = None
        cur = self.head
        self.tail = self.head
        while cur:
            next_node = cur.next
            cur.next = prev
            prev = cur
            cur = next_node
        self.head = prev

ll = SinglyLinkedList()

# Empty list
ll.display()
ll.reverse()
ll.delete(10)

# Single-node list
ll.insert_at_end(10)
ll.reverse()
ll.display()

# Multiple nodes
ll.insert_at_end(20)
ll.insert_at_end(30)
ll.insert_at_beginning(5)

# Insert at different positions
ll.insert_at_pos(2, 15)
ll.insert_at_pos(5, 40)

# Search and delete
ll.search(20)
ll.delete(15)
ll.delete(5)
ll.delete(40)

# Reverse
ll.reverse()
ll.display()