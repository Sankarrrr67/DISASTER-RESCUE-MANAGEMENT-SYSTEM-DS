class Searching:
    """
    Linear Search and Binary Search algorithms for DRMS records.
    """

    @staticmethod
    def linear_search(records, target, key="id"):
        """
        Sequentially scans `records` comparing `record[key]` against `target`.
        Time Complexity:
          - Best: O(1) (target at first position)
          - Average/Worst: O(n)
        Space Complexity: O(1)
        Returns:
          Index of matching record in list, or -1 if not found.
        """
        if not records or target is None:
            return -1

        target_str = str(target).strip().casefold()
        for index, record in enumerate(records):
            val = record.get(key) if isinstance(record, dict) else getattr(record, key, None)
            if val is not None:
                # Exact match or case-insensitive string match
                if val == target or str(val).strip().casefold() == target_str:
                    return index
        return -1

    @staticmethod
    def linear_search_record(records, target, key="id"):
        """
        Linear search that returns the matching record and steps taken.
        Returns:
          dict: {"record": record, "index": index, "steps": steps} or None
        """
        if not records or target is None:
            return {"record": None, "index": -1, "steps": 0}

        target_str = str(target).strip().casefold()
        for index, record in enumerate(records):
            val = record.get(key) if isinstance(record, dict) else getattr(record, key, None)
            if val is not None:
                if val == target or str(val).strip().casefold() == target_str:
                    return {"record": record, "index": index, "steps": index + 1}
        return {"record": None, "index": -1, "steps": len(records)}

    @staticmethod
    def binary_search(sorted_records, target, key="id"):
        """
        Binary Search over a pre-sorted list of records.
        Requires sorted_records to be ordered ascending by `key`.
        Time Complexity:
          - Best: O(1) (target at midpoint)
          - Average/Worst: O(log n)
        Space Complexity: O(1)
        Returns:
          Index of matching record, or -1 if not found or collection is empty.
        """
        if not sorted_records or target is None:
            return -1

        low = 0
        high = len(sorted_records) - 1

        while low <= high:
            mid = (low + high) // 2
            mid_val = sorted_records[mid].get(key) if isinstance(sorted_records[mid], dict) else getattr(sorted_records[mid], key, None)

            if mid_val is None:
                low = mid + 1
                continue

            if mid_val == target:
                return mid
            elif mid_val < target:
                low = mid + 1
            else:
                high = mid - 1

        return -1

    @staticmethod
    def binary_search_record(sorted_records, target, key="id"):
        """
        Binary search returning the record and the number of split steps taken.
        Returns:
          dict: {"record": record, "index": index, "steps": steps}
        """
        if not sorted_records or target is None:
            return {"record": None, "index": -1, "steps": 0}

        low = 0
        high = len(sorted_records) - 1
        steps = 0

        while low <= high:
            steps += 1
            mid = (low + high) // 2
            mid_val = sorted_records[mid].get(key) if isinstance(sorted_records[mid], dict) else getattr(sorted_records[mid], key, None)

            if mid_val is None:
                low = mid + 1
                continue

            if mid_val == target:
                return {"record": sorted_records[mid], "index": mid, "steps": steps}
            elif mid_val < target:
                low = mid + 1
            else:
                high = mid - 1

        return {"record": None, "index": -1, "steps": steps}
