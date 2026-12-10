class DynamicProgramming:
    """
    0/1 Knapsack Dynamic Programming for optimal disaster relief cargo packing.
    
    Problem Model:
      Given a fleet vehicle (helicopter, amphibious boat, emergency drone) with
      a payload capacity W (kg or payload units), and a set of n relief resources,
      each with an integer weight w_i and survival utility/benefit value v_i,
      determine the combination of resources that maximizes total relief value
      without exceeding vehicle payload capacity W.
    
    Recurrence Relation:
      dp[i][w] = dp[i-1][w]                                    if w_i > w
      dp[i][w] = max(dp[i-1][w], v_i + dp[i-1][w - w_i])       if w_i <= w
    
    Complexity:
      Time Complexity: O(n * W)
      Space Complexity: O(n * W)
    """

    @staticmethod
    def allocate_resources(resources, capacity):
        """
        Solves 0/1 Knapsack problem using dynamic programming table.
        
        Args:
          resources (list): List of dicts, each with 'weight' (int) and 'value' (int or float).
          capacity (int): Maximum vehicle carrying capacity (non-negative integer).
        
        Returns:
          dict: {
            "selected_resources": list of selected resource items,
            "total_value": int or float,
            "total_weight": int,
            "capacity": int,
            "item_count": int,
            "dp_table_dimensions": (n+1, capacity+1),
            "table_preview": small preview of DP states
          }
        """
        # Edge cases: zero or negative capacity, or empty items
        if capacity is None or capacity <= 0 or not resources:
            return {
                "selected_resources": [],
                "total_value": 0,
                "total_weight": 0,
                "capacity": max(0, capacity or 0),
                "item_count": 0,
                "dp_table_dimensions": (0, 0),
                "table_preview": []
            }

        # Validate weights and values
        valid_items = []
        for it in resources:
            try:
                w = int(round(float(it.get("weight", 0))))
                v = int(round(float(it.get("value", 0))))
                if w >= 0 and v >= 0:
                    clean_item = dict(it)
                    clean_item["weight"] = w
                    clean_item["value"] = v
                    valid_items.append(clean_item)
            except (ValueError, TypeError):
                continue

        n = len(valid_items)
        if n == 0:
            return {
                "selected_resources": [],
                "total_value": 0,
                "total_weight": 0,
                "capacity": capacity,
                "item_count": 0,
                "dp_table_dimensions": (0, 0),
                "table_preview": []
            }

        cap_int = int(capacity)

        # Build 2D DP table: (n + 1) x (capacity + 1)
        dp = [[0] * (cap_int + 1) for _ in range(n + 1)]

        for i in range(1, n + 1):
            item = valid_items[i - 1]
            wt = item["weight"]
            val = item["value"]

            for w in range(cap_int + 1):
                dp[i][w] = dp[i - 1][w]
                if wt <= w:
                    option_val = val + dp[i - 1][w - wt]
                    if option_val > dp[i][w]:
                        dp[i][w] = option_val

        # Backtrack to identify selected items
        selected = []
        rem_cap = cap_int
        for i in range(n, 0, -1):
            if dp[i][rem_cap] != dp[i - 1][rem_cap]:
                item = valid_items[i - 1]
                selected.append(item)
                rem_cap -= item["weight"]

        selected.reverse()
        total_weight = sum(item["weight"] for item in selected)
        total_value = dp[n][cap_int]

        # Verify invariant: total_weight <= capacity
        assert total_weight <= cap_int, "Selected weight exceeds cargo capacity!"

        # Create a small table preview for pedagogical display (up to 5 items, sample columns)
        col_step = max(1, cap_int // 6)
        sample_cols = list(range(0, cap_int + 1, col_step))
        if cap_int not in sample_cols:
            sample_cols.append(cap_int)

        table_preview = []
        for i in range(min(6, n + 1)):
            row_label = f"Item {i}: {valid_items[i-1]['name'][:14]}" if i > 0 else "Base (0)"
            row_vals = [dp[i][c] for c in sample_cols]
            table_preview.append({"label": row_label, "row_values": row_vals})

        return {
            "selected_resources": selected,
            "total_value": total_value,
            "total_weight": total_weight,
            "capacity": cap_int,
            "item_count": len(selected),
            "total_candidates": n,
            "dp_table_dimensions": (n + 1, cap_int + 1),
            "sample_columns": sample_cols,
            "table_preview": table_preview
        }
