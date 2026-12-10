class Sorting:
    """
    Phase 3 Sorting Algorithms:
      - Merge Sort (Divide & Conquer, Stable) -> Used in Emergency Request Triage
      - Quick Sort (Pivot, Partitioning, Divide & Conquer) -> Educational Demonstration
      - Insertion Sort (Iterative Shift & Insert) -> Educational Demonstration
    """

    PRIORITY_RANKS = {
        "critical": 4,
        "high": 3,
        "medium": 2,
        "low": 1
    }

    # ============================================================
    # 1. MERGE SORT (Divide & Conquer - Stable)
    # ============================================================

    @staticmethod
    def _extract_val(record, key):
        if not isinstance(record, dict):
            return getattr(record, key, 0)
        val = record.get(key)
        # If sorting by priority string, convert to numerical rank
        if key == "priority" and isinstance(val, str):
            return Sorting.PRIORITY_RANKS.get(val.strip().casefold(), 0)
        return val if val is not None else 0

    @staticmethod
    def merge_sort(records, key="priority", descending=True):
        """
        Divide-and-Conquer Merge Sort for lists of records.
        Preserves stable relative ordering for equal keys.
        Time Complexity: O(n log n) in all cases (Best, Worst, Average).
        Space Complexity: O(n)
        """
        if len(records) <= 1:
            return records.copy()

        middle = len(records) // 2
        left = Sorting.merge_sort(records[:middle], key, descending)
        right = Sorting.merge_sort(records[middle:], key, descending)

        return Sorting.merge(left, right, key, descending)

    @staticmethod
    def merge(left, right, key, descending):
        """
        Merge two sorted subarrays into a single sorted list.
        """
        result = []
        i = j = 0

        while i < len(left) and j < len(right):
            lv = Sorting._extract_val(left[i], key)
            rv = Sorting._extract_val(right[j], key)

            # Stable comparison (>= preserves left-hand arrival order on equality)
            take_left = (lv >= rv) if descending else (lv <= rv)
            if take_left:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1

        result.extend(left[i:])
        result.extend(right[j:])
        return result

    # ============================================================
    # 2. QUICK SORT (Partition & Conquer)
    # ============================================================

    @staticmethod
    def quick_sort(records, key="id", descending=False):
        """
        Quick Sort using median-of-three / middle element pivot partitioning.
        Time Complexity:
          - Best/Average: O(n log n)
          - Worst: O(n^2) (rare with middle pivot)
        Space Complexity: O(log n) auxiliary stack
        """
        if len(records) <= 1:
            return records.copy()

        arr = records.copy()
        pivot_item = arr[len(arr) // 2]
        pivot_val = Sorting._extract_val(pivot_item, key)

        less = []
        equal = []
        greater = []

        for item in arr:
            val = Sorting._extract_val(item, key)
            if val < pivot_val:
                less.append(item)
            elif val > pivot_val:
                greater.append(item)
            else:
                equal.append(item)

        if descending:
            return Sorting.quick_sort(greater, key, descending) + equal + Sorting.quick_sort(less, key, descending)
        else:
            return Sorting.quick_sort(less, key, descending) + equal + Sorting.quick_sort(greater, key, descending)

    @staticmethod
    def quick_sort_trace(records, key="id", descending=False):
        """
        Executes Quick Sort and captures partition steps for educational display.
        Returns:
          dict: {"sorted": list, "steps": list_of_step_descriptions}
        """
        steps = []

        def _qs(sub_arr, depth=0):
            if len(sub_arr) <= 1:
                return sub_arr

            pivot_item = sub_arr[len(sub_arr) // 2]
            pivot_val = Sorting._extract_val(pivot_item, key)
            pivot_name = pivot_item.get("name", pivot_item.get("victim_code", str(pivot_item.get("id")))) if isinstance(pivot_item, dict) else str(pivot_item)

            less = [x for x in sub_arr if Sorting._extract_val(x, key) < pivot_val]
            equal = [x for x in sub_arr if Sorting._extract_val(x, key) == pivot_val]
            greater = [x for x in sub_arr if Sorting._extract_val(x, key) > pivot_val]

            step_desc = f"Depth {depth}: Pivot '{pivot_name}' (Key={pivot_val}) -> Partitioned into {len(less)} smaller, {len(equal)} equal, {len(greater)} larger elements."
            steps.append(step_desc)

            if descending:
                return _qs(greater, depth + 1) + equal + _qs(less, depth + 1)
            else:
                return _qs(less, depth + 1) + equal + _qs(greater, depth + 1)

        sorted_res = _qs(records)
        return {"sorted": sorted_res, "steps": steps}

    # ============================================================
    # 3. INSERTION SORT (Incremental Shift & Insert)
    # ============================================================

    @staticmethod
    def insertion_sort(records, key="id", descending=False):
        """
        Insertion Sort for small or nearly sorted collections.
        Iteratively selects the next element, shifts larger elements right,
        and inserts into the correct sorted position.
        Time Complexity:
          - Best: O(n) (already sorted)
          - Average/Worst: O(n^2)
        Space Complexity: O(1) in-place
        """
        arr = [x.copy() if isinstance(x, dict) else x for x in records]
        n = len(arr)

        for i in range(1, n):
            current_item = arr[i]
            current_val = Sorting._extract_val(current_item, key)
            j = i - 1

            if descending:
                while j >= 0 and Sorting._extract_val(arr[j], key) < current_val:
                    arr[j + 1] = arr[j]
                    j -= 1
            else:
                while j >= 0 and Sorting._extract_val(arr[j], key) > current_val:
                    arr[j + 1] = arr[j]
                    j -= 1

            arr[j + 1] = current_item

        return arr

    @staticmethod
    def insertion_sort_trace(records, key="id", descending=False):
        """
        Executes Insertion Sort and records shift traces for educational display.
        """
        arr = [x.copy() if isinstance(x, dict) else x for x in records]
        n = len(arr)
        steps = []

        for i in range(1, n):
            current_item = arr[i]
            current_val = Sorting._extract_val(current_item, key)
            item_label = current_item.get("name", current_item.get("victim_code", str(current_val))) if isinstance(current_item, dict) else str(current_val)
            j = i - 1
            shifts = 0

            if descending:
                while j >= 0 and Sorting._extract_val(arr[j], key) < current_val:
                    arr[j + 1] = arr[j]
                    j -= 1
                    shifts += 1
            else:
                while j >= 0 and Sorting._extract_val(arr[j], key) > current_val:
                    arr[j + 1] = arr[j]
                    j -= 1
                    shifts += 1

            arr[j + 1] = current_item
            steps.append(f"Pass {i}: Picked '{item_label}' (Val={current_val}) -> Shifted {shifts} element(s) to insert at index {j + 1}.")

        return {"sorted": arr, "steps": steps}
