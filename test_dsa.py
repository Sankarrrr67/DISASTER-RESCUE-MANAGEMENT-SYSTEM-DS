from dsa.linked_list import LinkedList
from dsa.stack import Stack
from dsa.queue import Queue

# Test Linked List
victims = LinkedList()
victims.insert({"id": 1, "name": "Rahul"})
victims.insert({"id": 2, "name": "Anjali"})

print("Linked List:", victims.traverse())
print("Linked List size:", victims.size)

# Test Stack
stack = Stack()
stack.push("Flood")
stack.push("Fire")

print("Stack top:", stack.peek())
print("Stack removed:", stack.pop())

# Test Queue
queue = Queue()
queue.enqueue("Request 1")
queue.enqueue("Request 2")

print("Queue front:", queue.front())
print("Queue removed:", queue.dequeue())
# Test Binary Tree
from dsa.tree import TreeNode, BinaryTree, BinarySearchTree

tree = BinaryTree()
tree.root = TreeNode(1)
tree.root.left = TreeNode(2)
tree.root.right = TreeNode(3)

print("\n--- Binary Tree ---")
print("Preorder:", tree.preorder(tree.root))
print("Inorder:", tree.inorder(tree.root))
print("Postorder:", tree.postorder(tree.root))

# Test Binary Search Tree
bst = BinarySearchTree()

for value in [50, 30, 70, 20, 40, 60, 80]:
    bst.insert(value)

print("\n--- Binary Search Tree ---")
print("Sorted values:", bst.inorder())
print("Search 60:", bst.search(60))
print("Search 90:", bst.search(90))
# Test Graph, BFS and DFS
from dsa.graph import Graph

graph = Graph()

graph.add_road("Rescue Center", "Village A")
graph.add_road("Rescue Center", "Village B")
graph.add_road("Village A", "Hospital")
graph.add_road("Village B", "Village C")

print("\n--- Graph ---")
print("Adjacency List:", graph.adjacency_list)
print("BFS:", graph.bfs("Rescue Center"))
print("DFS:", graph.dfs("Rescue Center"))
# Test Searching Algorithms
from dsa.searching import Searching

records = [
    {"id": 1, "name": "Rahul"},
    {"id": 2, "name": "Anjali"},
    {"id": 3, "name": "Arun"},
    {"id": 4, "name": "Priya"}
]

print("\n--- Searching Algorithms ---")

print(
    "Linear Search:",
    Searching.linear_search(records, 3)
)

print(
    "Binary Search:",
    Searching.binary_search(records, 3)
)

print(
    "Search missing ID:",
    Searching.linear_search(records, 10)
)
# Test Merge Sort
from dsa.sorting import Sorting

emergency_requests = [
    {"id": 1, "priority": 2, "location": "Village A"},
    {"id": 2, "priority": 5, "location": "Village B"},
    {"id": 3, "priority": 1, "location": "Village C"},
    {"id": 4, "priority": 4, "location": "Village D"},
    {"id": 5, "priority": 3, "location": "Village E"}
]

print("\n--- Merge Sort ---")

sorted_requests = Sorting.merge_sort(
    emergency_requests,
    key="priority",
    descending=True
)

print("Requests by priority:")

for request in sorted_requests:
    print(
        "ID:", request["id"],
        "| Priority:", request["priority"],
        "| Location:", request["location"]
    )
    # Test Greedy Algorithm
from dsa.greedy import GreedyAlgorithm

teams = [
    {"id": 1, "location": 10, "available": True},
    {"id": 2, "location": 5, "available": False},
    {"id": 3, "location": 8, "available": True},
    {"id": 4, "location": 15, "available": True}
]

emergency_location = 9

print("\n--- Greedy Rescue Team Selection ---")

greedy_result = GreedyAlgorithm.select_rescue_team(
    teams,
    emergency_location
)
selected_team = greedy_result.get("selected_team") if isinstance(greedy_result, dict) and "selected_team" in greedy_result else greedy_result

if selected_team:
    print("Selected Team ID:", selected_team["id"])
    print("Team Location:", selected_team["location"])
else:
    print("No available rescue teams.")
    # Test Dynamic Programming
from dsa.dynamic_programming import DynamicProgramming

resources = [
    {"name": "Medical Kits", "weight": 3, "value": 4},
    {"name": "Rescue Boat", "weight": 4, "value": 5},
    {"name": "Ambulance", "weight": 5, "value": 7},
    {"name": "Food Supplies", "weight": 2, "value": 3}
]

print("\n--- Dynamic Programming: Resource Allocation ---")

result = DynamicProgramming.allocate_resources(
    resources,
    capacity=7
)

print("Selected Resources:")

for resource in result["selected_resources"]:
    print(
        resource["name"],
        "| Weight:", resource["weight"],
        "| Value:", resource["value"]
    )

print("Maximum Total Value:", result["total_value"])
# Test Backtracking
from dsa.backtracking import Backtracking

rescue_graph = {
    "Rescue Center": ["Village A", "Village B"],
    "Village A": ["Rescue Center", "Hospital"],
    "Village B": ["Rescue Center", "Hospital"],
    "Hospital": ["Village A", "Village B"]
}

blocked_roads = {
    ("Rescue Center", "Village A")
}

print("\n--- Backtracking: Alternative Rescue Route ---")

route = Backtracking.find_route(
    rescue_graph,
    "Rescue Center",
    "Hospital",
    blocked_roads
)

print("Alternative Route:", route)