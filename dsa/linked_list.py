class Node:
    """
    Singly linked list node storing DRMS victim data.
    """
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    """
    Singly Linked List for dynamic in-memory Victim record management.
    Supports node insertion, deletion by victim ID, traversal, and linear searching.
    """
    def __init__(self):
        self.head = None
        self.size = 0

    def insert(self, data):
        """
        Insert a new victim record at the end of the linked list.
        Time Complexity: O(n) or O(1) with tail pointer.
        """
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next is not None:
                current = current.next
            current.next = new_node
        self.size += 1

    def delete(self, victim_id):
        """
        Delete a victim record matching the given ID from the linked list.
        Time Complexity: O(n)
        Returns True if deleted, False if not found.
        """
        previous = None
        current = self.head
        while current is not None:
            curr_id = current.data.get("id") if isinstance(current.data, dict) else getattr(current.data, "id", None)
            if curr_id == victim_id:
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next
                self.size -= 1
                return True
            previous, current = current, current.next
        return False

    def search(self, victim_id):
        """
        Search for a victim record by victim ID or victim code.
        Time Complexity: O(n)
        Returns the victim record dictionary if found, else None.
        """
        current = self.head
        while current is not None:
            data = current.data
            if isinstance(data, dict):
                if data.get("id") == victim_id or data.get("victim_code") == victim_id:
                    return data
            current = current.next
        return None

    def traverse(self):
        """
        Traverse the entire linked list from head to tail and return all records.
        Time Complexity: O(n)
        """
        records = []
        current = self.head
        while current is not None:
            records.append(current.data)
            current = current.next
        return records

    def to_list(self):
        return self.traverse()

    def is_empty(self):
        return self.head is None
