from collections import deque


class TreeNode:
    """
    Binary Tree node storing data and left/right child pointers.
    """
    def __init__(self, key, data=None):
        self.key = key
        self.data = data if data is not None else key
        self.left = None
        self.right = None


class BinaryTree:
    """
    General Binary Tree implementation with level-order insertion
    and Preorder, Inorder, and Postorder traversals.
    Time Complexity:
      - Insertion (Level-Order): O(n)
      - Traversals: O(n)
    """
    def __init__(self):
        self.root = None

    def insert(self, key, data=None):
        """
        Insert a new node using level-order (breadth-first) placement
        to maintain a complete binary tree structure.
        """
        new_node = TreeNode(key, data)
        if self.root is None:
            self.root = new_node
            return

        queue = deque([self.root])
        while queue:
            current = queue.popleft()
            if current.left is None:
                current.left = new_node
                return
            else:
                queue.append(current.left)

            if current.right is None:
                current.right = new_node
                return
            else:
                queue.append(current.right)

    def preorder(self, node=None):
        """
        Root -> Left -> Right traversal.
        """
        if node is None and self.root is None:
            return []
        target = node if node is not None else self.root

        result = []
        def traverse(curr):
            if curr is not None:
                result.append(curr.key)
                traverse(curr.left)
                traverse(curr.right)
        traverse(target)
        return result

    def inorder(self, node=None):
        """
        Left -> Root -> Right traversal.
        """
        if node is None and self.root is None:
            return []
        target = node if node is not None else self.root

        result = []
        def traverse(curr):
            if curr is not None:
                traverse(curr.left)
                result.append(curr.key)
                traverse(curr.right)
        traverse(target)
        return result

    def postorder(self, node=None):
        """
        Left -> Right -> Root traversal.
        """
        if node is None and self.root is None:
            return []
        target = node if node is not None else self.root

        result = []
        def traverse(curr):
            if curr is not None:
                traverse(curr.left)
                traverse(curr.right)
                result.append(curr.key)
        traverse(target)
        return result


class BinarySearchTree:
    """
    Binary Search Tree (BST) for hierarchical indexing and victim lookup.
    Left Subtree < Root < Right Subtree.
    Supports inserting scalar keys or victim record dictionaries.
    Time Complexity:
      - Average Insert/Search: O(log n)
      - Worst-case (degenerate): O(n)
      - Inorder Traversal: O(n) (yields strictly ascending sorted order)
    """
    def __init__(self):
        self.root = None
        self.size = 0

    def insert(self, key_or_record, data=None):
        """
        Insert into BST. If key_or_record is a dict with 'id',
        uses dict['id'] as the comparison key and the dict as data.
        Handles duplicate keys by updating data without corrupting structure.
        """
        if isinstance(key_or_record, dict) and "id" in key_or_record:
            key = key_or_record["id"]
            val = key_or_record
        else:
            key = key_or_record
            val = data if data is not None else key_or_record

        new_node = TreeNode(key, val)
        if self.root is None:
            self.root = new_node
            self.size += 1
            return

        current = self.root
        while True:
            if key < current.key:
                if current.left is None:
                    current.left = new_node
                    self.size += 1
                    return
                current = current.left
            elif key > current.key:
                if current.right is None:
                    current.right = new_node
                    self.size += 1
                    return
                current = current.right
            else:
                # Duplicate key: update record data
                current.data = val
                return

    def search(self, key):
        """
        Search for a record by key in the BST.
        Returns the stored record/data if found, or None if not found or tree is empty.
        """
        if self.root is None or key is None:
            return None

        current = self.root
        while current is not None:
            if key == current.key:
                return current.data
            elif key < current.key:
                current = current.left
            else:
                current = current.right
        return None

    def contains(self, key):
        """Returns True if key is found, False otherwise."""
        return self.search(key) is not None

    def inorder(self):
        """
        In-order traversal yielding ascending keys.
        Empty tree returns [].
        """
        result = []
        def visit(node):
            if node is not None:
                visit(node.left)
                result.append(node.key)
                visit(node.right)
        visit(self.root)
        return result

    def inorder_records(self):
        """In-order traversal yielding full stored records in key-sorted order."""
        result = []
        def visit(node):
            if node is not None:
                visit(node.left)
                result.append(node.data)
                visit(node.right)
        visit(self.root)
        return result

    def is_empty(self):
        return self.root is None
