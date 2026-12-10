class Stack:
    """
    LIFO (Last-In, First-Out) Stack for tracking DRMS operational activities.
    Latest rescue actions, allocations, and mutations are pushed to the top,
    enabling fast inspection of the most recent events and potential rollback.
    Time Complexity:
      - Push: O(1)
      - Pop: O(1)
      - Peek: O(1)
    """
    def __init__(self):
        self.items = []

    def push(self, item):
        """Push an operation onto the top of the stack."""
        self.items.append(item)

    def pop(self):
        """Pop and return the most recent operation from the top of the stack."""
        return self.items.pop() if self.items else None

    def peek(self):
        """Inspect the top element on the stack without removing it."""
        return self.items[-1] if self.items else None

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)

    def to_list(self):
        """Return stack items from top to bottom."""
        return list(reversed(self.items))

    def clear(self):
        self.items.clear()
