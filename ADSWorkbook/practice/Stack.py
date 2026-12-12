class Node:
    def __init__(self, val):
        self.val = val
        self.next = None
class Stack:
    def __init__(self):
        self.top = None
    def is_empty(self):
        if not self.top: return True
    def push(self, val):
        new = Node(val)
        new.next = self.top
        self.top = new
    def pop(self):
        if self.is_empty(): 
            val = self.top.val
            self.top = self.top.next
            return val
        else:
            return None
    def peek(self):
        print(self.top.val)
        
    def infix_to_prefix(self, expressionstring):
        for _ in expressionstring:
            if _ in 