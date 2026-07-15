"""
Data Structures & Algorithms (DSA) Implementation
This module implements custom data structures to satisfy the project's DSA requirements,
complete with documented Time and Space Complexities.
"""

class StackNode:
    def __init__(self, data):
        self.data = data
        self.next = None

class UndoStack:
    """
    A custom LIFO Stack used to support undo operations (e.g., Undo Last Food Entry, Undo Last Exercise).
    Time Complexity:
        - Push: O(1)
        - Pop: O(1)
        - Peek: O(1)
        - Is Empty: O(1)
    Space Complexity: O(N) where N is the number of elements in the stack.
    """
    def __init__(self):
        self.top = None
        self._size = 0

    def push(self, data):
        node = StackNode(data)
        node.next = self.top
        self.top = node
        self._size += 1

    def pop(self):
        if self.is_empty():
            return None
        popped_node = self.top
        self.top = self.top.next
        self._size -= 1
        return popped_node.data

    def peek(self):
        if self.is_empty():
            return None
        return self.top.data

    def is_empty(self):
        return self.top is None

    def size(self):
        return self._size


class QueueNode:
    def __init__(self, data):
        self.data = data
        self.next = None

class RequestQueue:
    """
    A custom FIFO Queue used to manage prediction or report generation requests.
    Time Complexity:
        - Enqueue: O(1)
        - Dequeue: O(1)
        - Is Empty: O(1)
    Space Complexity: O(N) where N is the number of elements in the queue.
    """
    def __init__(self):
        self.front = None
        self.rear = None
        self._size = 0

    def enqueue(self, data):
        node = QueueNode(data)
        if self.rear is None:
            self.front = self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self._size += 1

    def dequeue(self):
        if self.is_empty():
            return None
        temp = self.front
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self._size -= 1
        return temp.data

    def is_empty(self):
        return self.front is None

    def size(self):
        return self._size


class BSTNode:
    def __init__(self, key, value):
        self.key = key  # Food Name (string, lowercase for case insensitivity)
        self.value = value  # Food item dictionary: { 'calories': float, 'category': string }
        self.left = None
        self.right = None

class FoodBST:
    """
    A custom Binary Search Tree (BST) for fast O(log N) food lookup by name.
    Time Complexity:
        - Insert: O(log N) average, O(N) worst-case (if unbalanced)
        - Search: O(log N) average, O(N) worst-case (if unbalanced)
        - Inorder Traversal (Sorted retrieval): O(N)
    Space Complexity: O(N)
    """
    def __init__(self):
        self.root = None

    def insert(self, key, value):
        key_lower = key.lower()
        self.root = self._insert_recursive(self.root, key_lower, value)

    def _insert_recursive(self, root, key, value):
        if root is None:
            return BSTNode(key, value)
        if key < root.key:
            root.left = self._insert_recursive(root.left, key, value)
        elif key > root.key:
            root.right = self._insert_recursive(root.right, key, value)
        else:
            # Overwrite if duplicate key
            root.value = value
        return root

    def search(self, key):
        key_lower = key.lower()
        node = self._search_recursive(self.root, key_lower)
        return node.value if node else None

    def _search_recursive(self, root, key):
        if root is None or root.key == key:
            return root
        if key < root.key:
            return self._search_recursive(root.left, key)
        return self._search_recursive(root.right, key)

    def get_all_sorted(self):
        """
        Returns all elements sorted alphabetically.
        """
        results = []
        self._inorder_recursive(self.root, results)
        return results

    def _inorder_recursive(self, root, results):
        if root:
            self._inorder_recursive(root.left, results)
            results.append(root.value)
            self._inorder_recursive(root.right, results)

    def search_prefix(self, prefix):
        """
        Returns all items that start with the prefix.
        Time Complexity: O(N) in worst case as we need to traverse nodes, but optimized.
        """
        prefix_lower = prefix.lower()
        results = []
        self._search_prefix_recursive(self.root, prefix_lower, results)
        return results

    def _search_prefix_recursive(self, root, prefix, results):
        if root is None:
            return
        
        if root.key.startswith(prefix):
            val = dict(root.value)
            val['name'] = root.key
            results.append(val)
            self._search_prefix_recursive(root.left, prefix, results)
            self._search_prefix_recursive(root.right, prefix, results)
        elif root.key > prefix:
            self._search_prefix_recursive(root.left, prefix, results)
        else:
            self._search_prefix_recursive(root.right, prefix, results)

class WorkoutGraph:
    """
    A Graph implementation representing workout recommendation networks.
    Vertices represent goals / categories (e.g., 'Weight Loss', 'Cardio', 'Strength').
    Edges represent recommended paths or transitions between workouts with weights representing intensity or difficulty.
    Time Complexity:
        - Add Vertex: O(1)
        - Add Edge: O(1)
        - Get Recommendations: O(V + E) using BFS/DFS
    Space Complexity: O(V + E)
    """
    def __init__(self):
        self.adjacency_list = {}

    def add_vertex(self, vertex):
        if vertex not in self.adjacency_list:
            self.adjacency_list[vertex] = []

    def add_edge(self, v1, v2, weight=1.0):
        self.add_vertex(v1)
        self.add_vertex(v2)
        # Undirected graph for workout recommendations relationships
        self.adjacency_list[v1].append((v2, weight))
        self.adjacency_list[v2].append((v1, weight))

    def get_neighbors(self, vertex):
        return self.adjacency_list.get(vertex, [])

    def recommend_workouts(self, start_node, depth=1):
        """
        Breadth-First Search (BFS) to find similar workouts.
        Time Complexity: O(V + E)
        """
        if start_node not in self.adjacency_list:
            return []
        
        visited = set([start_node])
        queue = [(start_node, 0)]
        recommendations = []
        
        while queue:
            node, curr_depth = queue.pop(0)
            if curr_depth > depth:
                break
            
            for neighbor, weight in self.adjacency_list.get(node, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    recommendations.append({'workout': neighbor, 'strength': weight})
                    queue.append((neighbor, curr_depth + 1))
                    
        return recommendations


# Helper Algorithms
def binary_search_food(food_list, target_name):
    """
    Binary Search algorithm on a sorted list of food dictionaries.
    Time Complexity: O(log N)
    Space Complexity: O(1)
    """
    low = 0
    high = len(food_list) - 1
    target_lower = target_name.lower()

    while low <= high:
        mid = (low + high) // 2
        mid_val = food_list[mid]['name'].lower()

        if mid_val == target_lower:
            return food_list[mid]
        elif mid_val < target_lower:
            low = mid + 1
        else:
            high = mid - 1
            
    return None


def merge_sort_by_key(data_list, key, reverse=False):
    """
    Merge Sort algorithm for sorting lists of records by a specific key.
    Time Complexity: O(N log N)
    Space Complexity: O(N)
    """
    if len(data_list) <= 1:
        return data_list

    mid = len(data_list) // 2
    left = merge_sort_by_key(data_list[:mid], key, reverse)
    right = merge_sort_by_key(data_list[mid:], key, reverse)

    return _merge(left, right, key, reverse)

def _merge(left, right, key, reverse):
    result = []
    i = j = 0

    while i < len(left) and j < len(right):
        left_val = left[i].get(key)
        right_val = right[j].get(key)
        
        # Handle None values gracefully
        if left_val is None: left_val = 0
        if right_val is None: right_val = 0

        condition = left_val > right_val if reverse else left_val < right_val
        if condition:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result
