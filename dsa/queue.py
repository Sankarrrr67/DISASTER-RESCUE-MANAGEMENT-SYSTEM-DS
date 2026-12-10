from collections import deque


class Queue:
    """
    FIFO (First-In, First-Out) Queue for emergency request triage.
    Earliest reported distress calls are dequeued and dispatched first.
    Time Complexity:
      - Enqueue: O(1)
      - Dequeue: O(1)
      - Front / Peek: O(1)
      - Rear: O(1)
    """
    def __init__(self):
        self.items = deque()

    def enqueue(self, item):
        """Add an emergency incident to the rear of the queue."""
        self.items.append(item)

    def dequeue(self):
        """Remove and return the emergency incident at the front of the queue."""
        return self.items.popleft() if self.items else None

    def front(self):
        """Inspect the emergency incident at the front of the queue without removing it."""
        return self.items[0] if self.items else None

    def peek(self):
        """Alias for front() per Queue ADT specification."""
        return self.front()

    def rear(self):
        """Inspect the most recently added item at the rear of the queue."""
        return self.items[-1] if self.items else None

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)

    def to_list(self):
        return list(self.items)
