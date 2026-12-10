import re


class GreedyAlgorithm:
    """
    Greedy Algorithm for DRMS Rescue Team Dispatch.
    
    Greedy Principle:
      At each dispatch event, evaluates all currently available rescue units,
      computes the dispatch transit distance to the emergency incident site,
      and greedily selects the unit with the minimum response distance (local optimum).
    
    Time Complexity: O(n) where n is the number of rescue teams.
    Space Complexity: O(1) auxiliary.
    """

    # Regional anchor coordinates (latitude, longitude proxy in km)
    REGION_COORDINATES = {
        "chiplun": (17.53, 73.51),
        "wayanad": (11.68, 76.13),
        "meppadi": (11.55, 76.12),
        "aluva": (10.10, 76.35),
        "kochi": (9.93, 76.26),
        "thrissur": (10.52, 76.21),
        "chalakudy": (10.30, 76.33),
        "alappuzha": (9.49, 76.33),
        "kuttanad": (9.42, 76.43),
        "joshimath": (30.55, 79.56),
        "chamoli": (30.41, 79.32),
        "uttarkashi": (30.72, 78.44),
        "puri": (19.81, 85.83),
        "paradeep": (20.31, 86.61),
        "cuttack": (20.46, 85.88),
        "bhuj": (23.24, 69.66),
        "anjar": (23.11, 70.02),
        "guwahati": (26.14, 91.73),
        "latur": (18.40, 76.58),
        "ooty": (11.41, 76.69),
        "chennai": (13.08, 80.27),
        "nagapattinam": (10.76, 79.84),
        "sikkim": (27.53, 88.51),
        "srinagar": (34.08, 74.79),
        "shimla": (31.10, 77.17),
        "sundarbans": (21.94, 88.90),
        "vijayawada": (16.50, 80.64)
    }

    @classmethod
    def calculate_distance(cls, loc_a, loc_b):
        """
        Calculate dispatch distance between two locations.
        Supports numeric km markers, regional city matching, or approximate coordinate euclidean distance.
        """
        if loc_a is None or loc_b is None:
            return 999.0

        # Numeric coordinates
        try:
            return round(abs(float(loc_a) - float(loc_b)), 1)
        except (ValueError, TypeError):
            pass

        str_a = str(loc_a).strip().casefold()
        str_b = str(loc_b).strip().casefold()

        if not str_a or not str_b:
            return 999.0

        if str_a == str_b:
            return 1.2  # same vicinity / base camp

        # Find matching region keys
        coord_a = None
        coord_b = None

        for reg, coord in cls.REGION_COORDINATES.items():
            if reg in str_a and coord_a is None:
                coord_a = coord
            if reg in str_b and coord_b is None:
                coord_b = coord

        if coord_a and coord_b:
            # Approximate distance in km using degree-to-km factor (1 deg ≈ 111 km)
            dlat = (coord_a[0] - coord_b[0]) * 111.0
            dlon = (coord_a[1] - coord_b[1]) * 105.0
            dist = (dlat ** 2 + dlon ** 2) ** 0.5
            return max(1.5, round(dist, 1))

        # Partial word token overlap (e.g. "Sector 4", "Riverbank")
        tokens_a = set(re.findall(r"\w+", str_a))
        tokens_b = set(re.findall(r"\w+", str_b))
        overlap = tokens_a.intersection(tokens_b)
        if overlap:
            return 3.5

        # Fallback deterministic distance based on string hash offset
        hash_val = abs(hash(str_a) - hash(str_b)) % 30 + 10
        return float(hash_val)

    @classmethod
    def select_rescue_team(cls, teams, emergency_location, max_radius_km=None):
        """
        Select the nearest available rescue team for an emergency incident.
        
        Steps:
          1. Filter teams to only those with status == 'Available'.
          2. Compute transit distance to emergency_location for each available team.
          3. Rank teams in ascending order of distance.
          4. Greedily pick the team with minimum distance.
        
        Returns:
          dict: {
             "selected_team": dict or None,
             "distance_km": float or None,
             "ranked_candidates": list of {team, distance_km},
             "available_count": int,
             "total_teams": int
          }
        """
        if not teams or not emergency_location:
            return {
                "selected_team": None,
                "distance_km": None,
                "ranked_candidates": [],
                "available_count": 0,
                "total_teams": len(teams) if teams else 0
            }

        # Filter strictly available teams
        available_candidates = []
        for team in teams:
            status = str(team.get("status", "")).strip().casefold()
            is_avail = team.get("available") is True or status in ("available", "ready", "standby")
            if is_avail:
                team_loc = team.get("location") or team.get("current_location") or "Base"
                dist = cls.calculate_distance(team_loc, emergency_location)
                if max_radius_km is None or dist <= max_radius_km:
                    available_candidates.append({
                        "team": team,
                        "team_id": team.get("id"),
                        "team_name": team.get("team_name"),
                        "team_code": team.get("team_code"),
                        "specialization": team.get("specialization"),
                        "location": team_loc,
                        "distance_km": dist
                    })

        if not available_candidates:
            return {
                "selected_team": None,
                "distance_km": None,
                "ranked_candidates": [],
                "available_count": 0,
                "total_teams": len(teams)
            }

        # Greedily sort by distance ascending
        available_candidates.sort(key=lambda x: x["distance_km"])
        best_candidate = available_candidates[0]

        return {
            "selected_team": best_candidate["team"],
            "team_details": best_candidate,
            "distance_km": best_candidate["distance_km"],
            "ranked_candidates": available_candidates,
            "available_count": len(available_candidates),
            "total_teams": len(teams)
        }
