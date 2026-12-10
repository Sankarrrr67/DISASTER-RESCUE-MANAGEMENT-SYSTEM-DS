import os
from functools import wraps

import mysql.connector
from mysql.connector import Error
from flask import (
    Flask, flash, redirect, render_template,
    request, url_for, session
)
from werkzeug.security import generate_password_hash, check_password_hash

from dsa.linked_list import LinkedList
from dsa.stack import Stack
from dsa.queue import Queue
from dsa.tree import BinaryTree, BinarySearchTree
from dsa.graph import Graph
from dsa.searching import Searching
from dsa.sorting import Sorting
from dsa.greedy import GreedyAlgorithm
from dsa.dynamic_programming import DynamicProgramming
from dsa.backtracking import Backtracking


app = Flask(__name__)

# Demonstration stack for recent DRMS actions during this running process.
# This is in-memory; it resets when Flask restarts.
rescue_history = Stack()

# Load environment variables from .env if present
env_file_path = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(env_file_path):
    with open(env_file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                key = key.strip()
                val = val.strip().strip("\"'")
                if key and key not in os.environ:
                    os.environ[key] = val

app.config["SECRET_KEY"] = os.getenv(
    "FLASK_SECRET_KEY",
    "drms-phase1-development-key"
)


# ============================================================
# MYSQL DATABASE CONFIGURATION
# ============================================================

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "drms_user"),
    "password": os.getenv("DB_PASSWORD", "drms123"),
    "database": os.getenv("DB_NAME", "drms"),
    "autocommit": False
}


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_db_connection():
    """
    Create and return a connection to the DRMS MySQL database.
    Returns None if the connection fails.
    """
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as error:
        app.logger.error("MySQL connection failed: %s", error)

    return None


# ============================================================
# LOGIN REQUIRED DECORATOR
# ============================================================

def login_required(view_function):
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access the dashboard.", "error")
            return redirect(url_for("login"))
        return view_function(*args, **kwargs)

    return wrapped_view


# ============================================================
# DATABASE HELPERS
# ============================================================

def fetch_all(query, params=()):
    """
    Execute a SELECT query and return all rows as dictionaries.
    """
    connection = get_db_connection()
    if connection is None:
        return None

    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params)
        return cursor.fetchall()
    except Error as error:
        app.logger.error("Database read failed: %s", error)
        return None
    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


def fetch_one(query, params=()):
    """
    Execute a SELECT query and return a single row as a dictionary.
    """
    connection = get_db_connection()
    if connection is None:
        return None

    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params)
        return cursor.fetchone()
    except Error as error:
        app.logger.error("Database read one failed: %s", error)
        return None
    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


def execute_query(query, params=()):
    """
    Execute INSERT, UPDATE or DELETE query.
    Returns True if successful.
    """
    connection = get_db_connection()
    if connection is None:
        return False

    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(query, params)
        connection.commit()
        return True
    except Error as error:
        app.logger.error("Database write failed: %s", error)
        connection.rollback()
        return False
    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


def paginate(items, page=1, per_page=10):
    """
    Helper function to paginate any in-memory list.
    """
    total_items = len(items) if items else 0
    total_pages = max(1, (total_items + per_page - 1) // per_page)
    page = max(1, min(page, total_pages)) if total_items > 0 else 1
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    paginated_items = items[start_idx:end_idx] if items else []

    return {
        "items": paginated_items,
        "page": page,
        "per_page": per_page,
        "total_items": total_items,
        "total_pages": total_pages,
        "has_prev": page > 1,
        "has_next": page < total_pages,
        "prev_page": page - 1,
        "next_page": page + 1,
    }


# ============================================================
# LINKED LIST BUILDER
# ============================================================

def build_victim_linked_list(victims):
    """
    Store victim database records inside the custom Linked List.
    This demonstrates the Linked List data structure required
    in the DRMS project.
    """
    victim_list = LinkedList()
    for victim in victims or []:
        victim_list.insert(victim)
    return victim_list


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/")
@login_required
def dashboard():
    counts = {
        "victims": 0,
        "emergencies": 0,
        "teams": 0,
        "resources": 0,
        "active_operations": 0,
        "available_teams": 0,
        "completed_missions": 0,
        "critical_cases": 0
    }

    # Fetch metric counts
    res_victims = fetch_one("SELECT COUNT(*) AS total FROM victims")
    if res_victims: counts["victims"] = res_victims["total"]

    res_emergencies = fetch_one("SELECT COUNT(*) AS total FROM emergency_requests")
    if res_emergencies: counts["emergencies"] = res_emergencies["total"]

    res_teams = fetch_one("SELECT COUNT(*) AS total FROM rescue_teams")
    if res_teams: counts["teams"] = res_teams["total"]

    res_resources = fetch_one("SELECT COUNT(*) AS total FROM resources")
    if res_resources: counts["resources"] = res_resources["total"]

    res_active = fetch_one("SELECT COUNT(*) AS total FROM rescue_operations WHERE status = 'In Progress'")
    if res_active: counts["active_operations"] = res_active["total"]

    res_avail_teams = fetch_one("SELECT COUNT(*) AS total FROM rescue_teams WHERE status = 'Available'")
    if res_avail_teams: counts["available_teams"] = res_avail_teams["total"]

    res_completed = fetch_one("SELECT COUNT(*) AS total FROM rescue_operations WHERE status = 'Completed'")
    if res_completed: counts["completed_missions"] = res_completed["total"]

    res_critical = fetch_one("SELECT COUNT(*) AS total FROM emergency_requests WHERE priority = 'Critical'")
    if res_critical: counts["critical_cases"] = res_critical["total"]

    # 1. Victims by Rescue Status
    status_rows = fetch_all(
        "SELECT status, COUNT(*) AS count FROM victims GROUP BY status ORDER BY count DESC"
    ) or []
    chart_victim_status = {
        "labels": [row["status"] for row in status_rows],
        "data": [row["count"] for row in status_rows]
    }

    # 2. Emergency Requests by Priority
    priority_rows = fetch_all(
        "SELECT priority, COUNT(*) AS count FROM emergency_requests GROUP BY priority ORDER BY FIELD(priority, 'Critical', 'High', 'Medium', 'Low')"
    ) or []
    chart_emergency_priority = {
        "labels": [row["priority"] for row in priority_rows],
        "data": [row["count"] for row in priority_rows]
    }

    # 3. Disaster Types Distribution
    disaster_rows = fetch_all(
        "SELECT disaster_type, COUNT(*) AS count FROM victims WHERE disaster_type IS NOT NULL AND disaster_type != '' GROUP BY disaster_type ORDER BY count DESC"
    ) or []
    chart_disaster_types = {
        "labels": [row["disaster_type"] for row in disaster_rows],
        "data": [row["count"] for row in disaster_rows]
    }

    # 4. Rescue Team Availability
    team_status_rows = fetch_all(
        "SELECT status, COUNT(*) AS count FROM rescue_teams GROUP BY status"
    ) or []
    chart_team_status = {
        "labels": [row["status"] for row in team_status_rows],
        "data": [row["count"] for row in team_status_rows]
    }

    # 5. Resource Availability vs Required Quantity
    resource_rows = fetch_all(
        "SELECT resource_name, quantity, required_quantity FROM resources ORDER BY id ASC LIMIT 8"
    ) or []
    chart_resources = {
        "labels": [r["resource_name"][:20] + "..." if len(r["resource_name"]) > 20 else r["resource_name"] for r in resource_rows],
        "available": [r["quantity"] for r in resource_rows],
        "required": [r["required_quantity"] for r in resource_rows]
    }

    # 6. Monthly Rescue Operations Trend
    monthly_rows = fetch_all(
        """
        SELECT DATE_FORMAT(start_time, '%b %Y') AS month_label,
               COUNT(*) AS op_count,
               COALESCE(SUM(people_rescued), 0) AS rescued_count
        FROM rescue_operations
        WHERE start_time IS NOT NULL
        GROUP BY month_label
        ORDER BY MIN(start_time) ASC
        """
    ) or []
    chart_monthly_trend = {
        "labels": [r["month_label"] for r in monthly_rows],
        "operations": [r["op_count"] for r in monthly_rows],
        "rescued": [int(r["rescued_count"]) for r in monthly_rows]
    }

    # Recent operational activity
    recent_activity = fetch_all(
        """
        SELECT ro.operation_code, ro.disaster_type, ro.location, ro.people_rescued,
               ro.status, ro.outcome, ro.completion_time,
               v.name AS victim_name, t.team_name
        FROM rescue_operations ro
        LEFT JOIN victims v ON ro.victim_code = v.victim_code
        LEFT JOIN rescue_teams t ON ro.team_code = t.team_code
        ORDER BY ro.id DESC
        LIMIT 6
        """
    ) or []

    charts = {
        "victim_status": chart_victim_status,
        "emergency_priority": chart_emergency_priority,
        "disaster_types": chart_disaster_types,
        "team_status": chart_team_status,
        "resources": chart_resources,
        "monthly_trend": chart_monthly_trend
    }

    return render_template(
        "dashboard.html",
        counts=counts,
        charts=charts,
        recent_activity=recent_activity
    )


# ============================================================
# VICTIM MANAGEMENT
# ============================================================

@app.route("/victims")
def victims():
    search_query = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "").strip()
    priority_filter = request.args.get("priority", "").strip()
    disaster_filter = request.args.get("disaster_type", "").strip()
    page = request.args.get("page", 1, type=int)

    query = "SELECT * FROM victims WHERE 1=1"
    params = []

    if search_query:
        query += " AND (name LIKE %s OR victim_code LIKE %s OR location LIKE %s OR disaster_type LIKE %s)"
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term, like_term, like_term])

    if status_filter:
        query += " AND status = %s"
        params.append(status_filter)

    if priority_filter:
        query += " AND priority = %s"
        params.append(priority_filter)

    if disaster_filter:
        query += " AND disaster_type = %s"
        params.append(disaster_filter)

    query += " ORDER BY id ASC"
    rows = fetch_all(query, params) or []

    # Build and traverse Linked List (DSA requirement)
    victim_list = build_victim_linked_list(rows)
    all_traversed = victim_list.traverse()

    # Paginate results
    pagination = paginate(all_traversed, page=page, per_page=10)

    # Distinct filter options for dropdowns
    statuses = ["Awaiting Rescue", "Rescue in Progress", "Rescued", "Hospitalised", "Critical"]
    priorities = ["Critical", "High", "Medium", "Low"]
    disasters = ["Flood", "Landslide", "Earthquake", "Cyclone"]

    return render_template(
        "victims.html",
        victims=pagination["items"],
        pagination=pagination,
        node_count=victim_list.size,
        search_query=search_query,
        status_filter=status_filter,
        priority_filter=priority_filter,
        disaster_filter=disaster_filter,
        statuses=statuses,
        priorities=priorities,
        disasters=disasters
    )


# ============================================================
# ADD VICTIM
# ============================================================

@app.route("/victims/add", methods=["GET", "POST"])
def add_victim():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        age = request.form.get("age", "").strip()
        gender = request.form.get("gender", "Other").strip()
        contact_number = request.form.get("contact_number", "").strip()
        disaster_type = request.form.get("disaster_type", "Flood").strip()
        location = request.form.get("location", "").strip()
        family_members = request.form.get("family_members", "1").strip()
        injury_severity = request.form.get("injury_severity", "Moderate").strip()
        condition_status = request.form.get("condition_status", "").strip()
        priority = request.form.get("priority", "Medium").strip()
        status = request.form.get("status", "Awaiting Rescue").strip()

        if (
            not all([name, age, location, condition_status])
            or not age.isdigit()
            or int(age) < 0
        ):
            flash("Enter a valid name, non-negative age, location, and medical condition.", "error")
            return render_template("add_victim.html")

        # Generate unique victim code
        code_rows = fetch_all("SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM victims")
        next_id = code_rows[0]["next_id"] if code_rows else 1
        victim_code = f"VIC{next_id:04d}"

        fam_count = int(family_members) if family_members.isdigit() else 1

        success = execute_query(
            """
            INSERT INTO victims
            (victim_code, name, age, gender, phone, contact_number, disaster_type,
             location, family_members, injury_severity, condition_status,
             priority, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                victim_code, name, int(age), gender, contact_number, contact_number,
                disaster_type, location, fam_count, injury_severity, condition_status,
                priority, status
            )
        )

        if success:
            rescue_history.push({
                "action": "Victim registered",
                "detail": f"{name} ({victim_code}) - {disaster_type} at {location}"
            })
            flash(f"Victim registered successfully! Code: {victim_code}", "success")
            return redirect(url_for("victims"))

        flash("Could not add victim. Check database connection.", "error")

    return render_template("add_victim.html")


# ============================================================
# DELETE VICTIM
# ============================================================

@app.post("/victims/delete/<int:victim_id>")
def delete_victim(victim_id):
    rows = fetch_all("SELECT * FROM victims ORDER BY id") or []
    victim_list = build_victim_linked_list(rows)

    # Demonstrate Linked List deletion
    victim_list.delete(victim_id)

    # Delete from MySQL
    success = execute_query("DELETE FROM victims WHERE id = %s", (victim_id,))
    if success:
        rescue_history.push({
            "action": "Victim record deleted",
            "detail": f"Victim ID #{victim_id} removed"
        })
        flash("Victim deleted successfully.", "success")
    else:
        flash("Could not delete victim from database.", "error")

    return redirect(url_for("victims"))


# ============================================================
# EMERGENCY MANAGEMENT
# ============================================================

@app.route("/emergencies")
def emergencies():
    search_query = request.args.get("search", "").strip()
    search_method = request.args.get("method", "linear").lower()
    priority_filter = request.args.get("priority", "").strip()
    status_filter = request.args.get("status", "").strip()
    page = request.args.get("page", 1, type=int)

    query = "SELECT * FROM emergency_requests WHERE 1=1"
    params = []

    if priority_filter:
        query += " AND priority = %s"
        params.append(priority_filter)

    if status_filter:
        query += " AND status = %s"
        params.append(status_filter)

    query += " ORDER BY created_at ASC, id ASC"
    rows = fetch_all(query, params) or []

    # Queue demonstrates FIFO arrival order
    emergency_queue = Queue()
    for item in rows:
        emergency_queue.enqueue(item)

    fifo_rows = []
    while not emergency_queue.is_empty():
        fifo_rows.append(emergency_queue.dequeue())

    # Search algorithm demonstration (Linear vs Binary)
    if search_query:
        if search_method == "binary":
            candidates = sorted(fifo_rows, key=lambda x: (x.get("requester_name") or "").casefold())
            normalized = [{**item, "_search_name": (item.get("requester_name") or "").casefold()} for item in candidates]
            idx = Searching.binary_search(normalized, search_query.casefold(), key="_search_name")
            fifo_rows = [candidates[idx]] if idx >= 0 else []
        else:
            normalized = [{**item, "_search_name": (item.get("requester_name") or "").casefold()} for item in fifo_rows]
            idx = Searching.linear_search(normalized, search_query.casefold(), key="_search_name")
            fifo_rows = [fifo_rows[idx]] if idx >= 0 else []

    # Merge Sort prioritizes incidents
    priority_order = {"critical": 4, "high": 3, "medium": 2, "low": 1}
    for item in fifo_rows:
        item["_priority_rank"] = priority_order.get((item.get("priority") or "").strip().casefold(), 0)

    displayed = Sorting.merge_sort(fifo_rows, key="_priority_rank", descending=True)
    for item in displayed:
        item.pop("_priority_rank", None)

    pagination = paginate(displayed, page=page, per_page=10)

    priorities = ["Critical", "High", "Medium", "Low"]
    statuses = ["Pending", "Dispatched", "In Progress", "Resolved"]

    return render_template(
        "emergencies.html",
        emergencies=pagination["items"],
        pagination=pagination,
        search_query=search_query,
        search_method=search_method,
        priority_filter=priority_filter,
        status_filter=status_filter,
        priorities=priorities,
        statuses=statuses
    )


# ============================================================
# ADD EMERGENCY
# ============================================================

@app.route("/emergencies/add", methods=["GET", "POST"])
def add_emergency():
    if request.method == "POST":
        requester_name = request.form.get("requester_name", "").strip()
        location = request.form.get("location", "").strip()
        emergency_type = request.form.get("emergency_type", "").strip()
        priority = request.form.get("priority", "Medium").strip()
        people_count = request.form.get("people_count", "1").strip()
        victim_id = request.form.get("victim_id", "").strip() or None
        assigned_team = request.form.get("assigned_team", "").strip() or "Pending Assignment"
        status = request.form.get("status", "Pending").strip()
        description = request.form.get("description", "").strip()

        if not all([requester_name, location, emergency_type, priority]):
            flash("Complete all required emergency fields.", "error")
            return render_template("add_emergency.html")

        # Generate unique request code
        code_rows = fetch_all("SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM emergency_requests")
        next_id = code_rows[0]["next_id"] if code_rows else 1
        request_code = f"REQ{next_id:04d}"

        count_num = int(people_count) if people_count.isdigit() else 1

        success = execute_query(
            """
            INSERT INTO emergency_requests
            (request_code, requester_name, location, emergency_type, priority,
             people_count, victim_code, assigned_team, status, description)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                request_code, requester_name, location, emergency_type, priority,
                count_num, victim_id, assigned_team, status, description
            )
        )

        if success:
            rescue_history.push({
                "action": "Emergency logged",
                "detail": f"{requester_name} ({request_code}) - {emergency_type} [{priority}]"
            })
            flash(f"Emergency request registered! Code: {request_code}", "success")
            return redirect(url_for("emergencies"))

        flash("Could not add emergency request.", "error")

    return render_template("add_emergency.html")


# ============================================================
# RESCUE TEAM MANAGEMENT
# ============================================================

@app.route("/teams")
def teams():
    search_query = request.args.get("search", "").strip()
    specialization_filter = request.args.get("specialization", "").strip()
    status_filter = request.args.get("status", "").strip()
    page = request.args.get("page", 1, type=int)

    query = "SELECT * FROM rescue_teams WHERE 1=1"
    params = []

    if search_query:
        query += " AND (team_name LIKE %s OR leader_name LIKE %s OR team_code LIKE %s OR current_location LIKE %s)"
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term, like_term, like_term])

    if specialization_filter:
        query += " AND specialization = %s"
        params.append(specialization_filter)

    if status_filter:
        query += " AND status = %s"
        params.append(status_filter)

    query += " ORDER BY id ASC"
    rows = fetch_all(query, params) or []
    pagination = paginate(rows, page=page, per_page=10)

    specializations = [
        "Flood Rescue", "Medical Assistance", "Fire and Safety",
        "Landslide Rescue", "Search and Recovery", "Emergency Transportation"
    ]
    statuses = ["Available", "Deployed", "On Standby", "Maintenance"]

    return render_template(
        "teams.html",
        teams=pagination["items"],
        pagination=pagination,
        search_query=search_query,
        specialization_filter=specialization_filter,
        status_filter=status_filter,
        specializations=specializations,
        statuses=statuses
    )


# ============================================================
# ADD RESCUE TEAM
# ============================================================

@app.route("/teams/add", methods=["GET", "POST"])
def add_team():
    if request.method == "POST":
        team_name = request.form.get("team_name", "").strip()
        leader_name = request.form.get("leader_name", "").strip()
        members_count = request.form.get("members_count", "").strip()
        specialization = request.form.get("specialization", "").strip()
        contact_number = request.form.get("contact_number", "").strip()
        current_location = request.form.get("current_location", "Main Base").strip()
        status = request.form.get("status", "Available").strip()

        if (
            not all([team_name, leader_name, members_count, specialization])
            or not members_count.isdigit()
            or int(members_count) < 1
        ):
            flash("Enter valid rescue team details and at least one member.", "error")
            return render_template("add_team.html")

        # Generate unique team code
        code_rows = fetch_all("SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM rescue_teams")
        next_id = code_rows[0]["next_id"] if code_rows else 1
        team_code = f"TEAM{next_id:04d}"

        success = execute_query(
            """
            INSERT INTO rescue_teams
            (team_code, team_name, leader_name, members_count, specialization,
             contact_number, location, status, completed_missions)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 0)
            """,
            (
                team_code, team_name, leader_name, int(members_count),
                specialization, contact_number, current_location, status
            )
        )

        if success:
            rescue_history.push({
                "action": "Rescue team registered",
                "detail": f"{team_name} ({team_code}) - {specialization}"
            })
            flash(f"Rescue team added successfully! Code: {team_code}", "success")
            return redirect(url_for("teams"))

        flash("Could not add rescue team.", "error")

    return render_template("add_team.html")


# ============================================================
# RESOURCE MANAGEMENT
# ============================================================

@app.route("/resources")
def resources():
    search_query = request.args.get("search", "").strip()
    category_filter = request.args.get("category", "").strip()
    status_filter = request.args.get("allocation_status", "").strip()
    page = request.args.get("page", 1, type=int)

    query = "SELECT * FROM resources WHERE 1=1"
    params = []

    if search_query:
        query += " AND (resource_name LIKE %s OR resource_code LIKE %s OR storage_location LIKE %s)"
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term, like_term])

    if category_filter:
        query += " AND category = %s"
        params.append(category_filter)

    if status_filter:
        query += " AND allocation_status = %s"
        params.append(status_filter)

    query += " ORDER BY id ASC"
    rows = fetch_all(query, params) or []

    # Flag shortage when quantity < required_quantity
    for item in rows:
        qty = item.get("quantity") or 0
        req = item.get("required_quantity") or 0
        item["is_shortage"] = qty < req

    pagination = paginate(rows, page=page, per_page=10)

    categories = [
        "Rations", "Medical", "Water & Sanitation",
        "Shelter & Comfort", "Rescue Equipment", "Logistics"
    ]
    statuses = ["Available", "Allocated", "Depleted", "Reserved"]

    return render_template(
        "resources.html",
        resources=pagination["items"],
        pagination=pagination,
        search_query=search_query,
        category_filter=category_filter,
        status_filter=status_filter,
        categories=categories,
        statuses=statuses
    )


# ============================================================
# ADD RESOURCE
# ============================================================

@app.route("/resources/add", methods=["GET", "POST"])
def add_resource():
    if request.method == "POST":
        resource_name = request.form.get("resource_name", "").strip()
        category = request.form.get("category", "General").strip()
        quantity = request.form.get("quantity", "0").strip()
        required_quantity = request.form.get("required_quantity", "0").strip()
        unit = request.form.get("unit", "units").strip()
        storage_location = request.form.get("storage_location", "").strip()
        resource_condition = request.form.get("resource_condition", "Good").strip()
        allocation_status = request.form.get("allocation_status", "Available").strip()

        if (
            not all([resource_name, quantity, unit, storage_location])
            or not quantity.isdigit()
            or int(quantity) < 0
        ):
            flash("Enter valid resource details and a non-negative quantity.", "error")
            return render_template("add_resource.html")

        # Generate unique resource code
        code_rows = fetch_all("SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM resources")
        next_id = code_rows[0]["next_id"] if code_rows else 1
        resource_code = f"RES{next_id:04d}"

        req_qty = int(required_quantity) if required_quantity.isdigit() else int(quantity)

        success = execute_query(
            """
            INSERT INTO resources
            (resource_code, resource_name, category, quantity, required_quantity,
             unit, storage_location, resource_condition, allocation_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                resource_code, resource_name, category, int(quantity), req_qty,
                unit, storage_location, resource_condition, allocation_status
            )
        )

        if success:
            rescue_history.push({
                "action": "Resource registered",
                "detail": f"{resource_name} ({resource_code}) - {quantity} {unit}"
            })
            flash(f"Resource registered successfully! Code: {resource_code}", "success")
            return redirect(url_for("resources"))

        flash("Could not add resource.", "error")

    return render_template("add_resource.html")


# ============================================================
# RESCUE HISTORY MODULE
# ============================================================

@app.route("/rescue-history")
def rescue_history_page():
    search_query = request.args.get("search", "").strip()
    outcome_filter = request.args.get("outcome", "").strip()
    page = request.args.get("page", 1, type=int)

    query = """
        SELECT ro.*,
               v.name AS victim_name,
               t.team_name,
               t.leader_name AS team_leader
        FROM rescue_operations ro
        LEFT JOIN victims v ON ro.victim_code = v.victim_code
        LEFT JOIN rescue_teams t ON ro.team_code = t.team_code
        WHERE 1=1
    """
    params = []

    if search_query:
        query += """ AND (ro.operation_code LIKE %s OR ro.location LIKE %s
                     OR ro.disaster_type LIKE %s OR v.name LIKE %s OR t.team_name LIKE %s)"""
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term, like_term, like_term, like_term])

    if outcome_filter:
        query += " AND ro.outcome = %s"
        params.append(outcome_filter)

    query += " ORDER BY ro.id DESC"
    operations = fetch_all(query, params) or []

    # Calculate summary metrics
    total_operations = len(operations)
    total_rescued = sum(int(op.get("people_rescued") or 0) for op in operations)
    successful_count = sum(1 for op in operations if str(op.get("outcome", "")).lower() in ("successful", "evacuated", "stabilized", "completed"))
    success_rate = round((successful_count / total_operations * 100), 1) if total_operations > 0 else 0

    pagination = paginate(operations, page=page, per_page=10)

    # In-memory LIFO Stack actions
    try:
        session_history = list(reversed(list(rescue_history.items)))
    except Exception:
        session_history = []

    outcomes = ["Successful", "Evacuated", "Stabilized", "Hospitalized", "Partial"]

    return render_template(
        "rescue_history.html",
        operations=pagination["items"],
        pagination=pagination,
        history=session_history,
        total_operations=total_operations,
        total_rescued=total_rescued,
        success_rate=success_rate,
        search_query=search_query,
        outcome_filter=outcome_filter,
        outcomes=outcomes
    )


# ============================================================
# DSA ALGORITHM LAB (13 Core Data Structures & Algorithms)
# ============================================================

# ============================================================
# DSA ALGORITHM LAB (All 16 Core Data Structures & Algorithms)
# ============================================================

@app.route("/algorithm-lab", methods=["GET", "POST"])
def algorithm_lab():
    results = {}

    # Handle Greedy Assignment save if requested via POST
    if request.method == "POST" and request.form.get("action") == "save_greedy_assignment":
        em_id = request.form.get("emergency_id", type=int)
        team_name = request.form.get("assigned_team", "").strip()
        team_id = request.form.get("team_id", type=int)
        dist_km = request.form.get("distance_km", "0")

        if em_id and team_name:
            execute_query(
                "UPDATE emergency_requests SET assigned_team = %s, status = 'Dispatched' WHERE id = %s",
                (team_name, em_id)
            )
            if team_id:
                execute_query(
                    "UPDATE rescue_teams SET status = 'Deployed' WHERE id = %s",
                    (team_id,)
                )
            rescue_history.push({
                "action": "Greedy Team Dispatched",
                "detail": f"{team_name} deployed to Emergency #{em_id} ({dist_km} km)"
            })
            flash(f"Greedy Assignment Saved: {team_name} dispatched to Emergency #{em_id} ({dist_km} km away).", "success")
            return redirect(url_for("algorithm_lab", selected_em_id=em_id))

    # 1. LINKED LIST (Traversing & Searching Live Victims)
    victim_records = fetch_all("SELECT id, victim_code, name, location, condition_status, age, injury_severity FROM victims ORDER BY id ASC") or []
    v_list = build_victim_linked_list(victim_records)
    search_ll_id = request.args.get("ll_search_id", type=int)
    results["linked_list"] = {
        "size": v_list.size,
        "head_node": v_list.head.data if v_list.head else None,
        "nodes": v_list.traverse()[:5],
        "search_id": search_ll_id,
        "search_result": v_list.search(search_ll_id) if search_ll_id is not None else None
    }

    # 2. QUEUE (FIFO Emergency Dispatch Simulation)
    raw_emergencies = fetch_all("SELECT id, request_code, requester_name, location, priority, people_count, emergency_type FROM emergency_requests ORDER BY id ASC") or []
    e_queue = Queue()
    for em in raw_emergencies:
        e_queue.enqueue(em)
    front_item = e_queue.front()
    rear_item = e_queue.rear()
    results["queue"] = {
        "size": e_queue.size(),
        "front": front_item,
        "peek": e_queue.peek(),
        "rear": rear_item,
        "sample": list(e_queue.items)[:5]
    }

    # 3. STACK (LIFO Action History)
    try:
        stack_items = list(reversed(list(rescue_history.items)))
    except Exception:
        stack_items = []
    results["stack"] = {
        "size": len(stack_items),
        "peek": stack_items[0] if stack_items else None,
        "actions": stack_items[:5]
    }

    # 4. GENERAL BINARY TREE (Preorder, Inorder, Postorder Traversals)
    b_tree = BinaryTree()
    tree_source_keys = [f"Zone-{v['id']}" for v in victim_records[:7]] or ["Z1", "Z2", "Z3", "Z4", "Z5", "Z6", "Z7"]
    for k in tree_source_keys:
        b_tree.insert(k)
    results["binary_tree"] = {
        "keys": tree_source_keys,
        "preorder": b_tree.preorder(),
        "inorder": b_tree.inorder(),
        "postorder": b_tree.postorder()
    }

    # 5. BINARY SEARCH TREE (BST for Live Victim Record Lookup)
    bst = BinarySearchTree()
    for row in victim_records:
        bst.insert(row)
    results["bst_sorted_ids"] = bst.inorder()
    target_victim_id = request.args.get("victim_id", 15, type=int)
    results["bst_search_id"] = target_victim_id
    results["bst_search_result"] = bst.search(target_victim_id) if target_victim_id is not None else None

    # 6, 7, 8. GRAPH, BFS & DFS (Disaster Zone Network with distances)
    graph = Graph()
    graph.add_road("Command Post Alpha (Aluva Base)", "Sector 1 (North Riverbank)", 4.5)
    graph.add_road("Command Post Alpha (Aluva Base)", "Sector 2 (Hillside Slopes)", 6.0)
    graph.add_road("Sector 1 (North Riverbank)", "Evacuation Camp Beta", 5.2)
    graph.add_road("Sector 2 (Hillside Slopes)", "Evacuation Camp Beta", 3.8)
    graph.add_road("Evacuation Camp Beta", "Central General Hospital", 4.0)
    graph.add_road("Sector 1 (North Riverbank)", "Harbor Relief Dock", 7.1)
    graph.add_road("Harbor Relief Dock", "Central General Hospital", 8.4)
    graph.add_road("Sector 2 (Hillside Slopes)", "Sector 3 (Lowland Flats)", 3.2)
    graph.add_road("Sector 3 (Lowland Flats)", "Evacuation Camp Beta", 4.6)

    bfs_start = request.args.get("bfs_start", "Command Post Alpha (Aluva Base)").strip()
    dfs_start = request.args.get("dfs_start", "Command Post Alpha (Aluva Base)").strip()
    if bfs_start not in graph.adjacency_list:
        bfs_start = "Command Post Alpha (Aluva Base)"
    if dfs_start not in graph.adjacency_list:
        dfs_start = "Command Post Alpha (Aluva Base)"

    results["graph_adjacency"] = graph.adjacency_list
    results["graph_roads"] = graph.get_roads()
    results["graph_locations"] = list(graph.adjacency_list.keys())
    results["bfs_start"] = bfs_start
    results["bfs_traversal"] = graph.bfs(bfs_start)
    results["dfs_start"] = dfs_start
    results["dfs_traversal"] = graph.dfs(dfs_start)

    # 9. LINEAR SEARCH (Live Victim Scan by Name or ID)
    search_victim_name = request.args.get("search_victim_name", "Ananya").strip()
    lin_res = Searching.linear_search_record(victim_records, search_victim_name, key="name")
    if not lin_res.get("record"):
        lin_res = Searching.linear_search_record(victim_records, search_victim_name, key="victim_code")
    results["linear_search"] = {
        "query": search_victim_name,
        "found": lin_res.get("record"),
        "steps_checked": lin_res.get("steps", 0)
    }

    # 10. BINARY SEARCH (Live ID Lookup in Sorted Array)
    sorted_victims_by_id = sorted(victim_records, key=lambda x: x["id"])
    binary_target_id = request.args.get("binary_victim_id", 15, type=int)
    bin_res = Searching.binary_search_record(sorted_victims_by_id, binary_target_id, key="id")
    results["binary_search"] = {
        "target": binary_target_id,
        "found": bin_res.get("record"),
        "index": bin_res.get("index", -1),
        "steps": bin_res.get("steps", 0)
    }

    # 11. MERGE SORT (Priority Triage on Emergencies)
    unranked_emergencies = list(raw_emergencies)
    sorted_emergencies = Sorting.merge_sort(unranked_emergencies, key="priority", descending=True)
    results["merge_sort"] = {
        "original_sample": raw_emergencies[:4],
        "sorted_sample": sorted_emergencies[:4]
    }

    # 12. QUICK SORT (Educational Demonstration with Partition Trace)
    # Sort victims by Age
    sample_for_qs = [dict(v) for v in victim_records[:8]]
    qs_res = Sorting.quick_sort_trace(sample_for_qs, key="age", descending=False)
    results["quick_sort"] = {
        "original": sample_for_qs,
        "sorted": qs_res["sorted"],
        "steps": qs_res["steps"]
    }

    # 13. INSERTION SORT (Educational Demonstration with Shift Trace)
    # Sort emergencies by people_count
    sample_for_is = [dict(e) for e in raw_emergencies[:7]]
    is_res = Sorting.insertion_sort_trace(sample_for_is, key="people_count", descending=True)
    results["insertion_sort"] = {
        "original": sample_for_is,
        "sorted": is_res["sorted"],
        "steps": is_res["steps"]
    }

    # 14. GREEDY ALGORITHM (Nearest Available Rescue Team Selection)
    teams_data = fetch_all("SELECT id, team_code, team_name, specialization, status, members_count, location FROM rescue_teams") or []
    selected_em_id = request.args.get("selected_em_id", type=int)
    chosen_emergency = None
    target_location = request.args.get("emergency_location", "").strip()

    if selected_em_id:
        chosen_emergency = next((em for em in raw_emergencies if em["id"] == selected_em_id), None)
        if chosen_emergency:
            target_location = chosen_emergency.get("location", "")

    if not target_location and raw_emergencies:
        chosen_emergency = raw_emergencies[0]
        selected_em_id = chosen_emergency["id"]
        target_location = chosen_emergency.get("location", "Riverbank Sector 4, Aluva")

    greedy_dispatch = GreedyAlgorithm.select_rescue_team(teams_data, target_location)
    results["greedy"] = {
        "emergency_location": target_location,
        "selected_emergency": chosen_emergency,
        "emergency_id": selected_em_id,
        "emergencies_list": raw_emergencies[:10],
        "candidate_teams": greedy_dispatch.get("ranked_candidates", [])[:5],
        "selected_team": greedy_dispatch.get("selected_team"),
        "distance_km": greedy_dispatch.get("distance_km")
    }

    # 15. DYNAMIC PROGRAMMING (0/1 Knapsack Resource Payload Optimization)
    db_resources = fetch_all("SELECT resource_code, resource_name, category, quantity, unit FROM resources WHERE quantity > 0") or []
    cargo_capacity = request.args.get("cargo_capacity", 35, type=int)
    if cargo_capacity is None or cargo_capacity <= 0:
        cargo_capacity = 35

    knapsack_items = []
    weights_map = {"Rations": 3, "Medical": 2, "Water & Sanitation": 5, "Rescue Equipment": 8, "Shelter & Comfort": 4, "Logistics": 6}
    values_map = {"Medical": 95, "Water & Sanitation": 85, "Rations": 80, "Rescue Equipment": 90, "Shelter & Comfort": 60, "Logistics": 50}

    for item in db_resources[:12]:
        cat = item.get("category", "General")
        w = weights_map.get(cat, 4)
        v = values_map.get(cat, 50)
        knapsack_items.append({
            "name": f"{item['resource_name']} ({item['resource_code']})",
            "weight": w,
            "value": v,
            "unit": item.get("unit", "units"),
            "category": cat
        })

    dp_allocation = DynamicProgramming.allocate_resources(knapsack_items, cargo_capacity)
    results["knapsack"] = {
        "capacity": cargo_capacity,
        "total_value": dp_allocation["total_value"],
        "total_weight": dp_allocation["total_weight"],
        "selected_resources": dp_allocation["selected_resources"],
        "sample_columns": dp_allocation.get("sample_columns", []),
        "table_preview": dp_allocation.get("table_preview", [])
    }

    # 16. BACKTRACKING (Alternative Evacuation Route Search avoiding blocked corridors)
    bt_start = request.args.get("bt_start", "Command Post Alpha (Aluva Base)").strip()
    bt_dest = request.args.get("bt_dest", "Central General Hospital").strip()
    bt_blocked_raw = request.args.get("bt_blocked", "Command Post Alpha (Aluva Base)::Sector 1 (North Riverbank)").strip()

    blocked_pairs = set()
    if bt_blocked_raw:
        for pair in bt_blocked_raw.split(";"):
            if "::" in pair:
                u, v = pair.split("::", 1)
                blocked_pairs.add((u.strip(), v.strip()))

    bt_trace_res = Backtracking.find_route_with_trace(
        graph.adjacency_list, bt_start, bt_dest, blocked_pairs
    )
    all_viable_routes = Backtracking.find_all_routes(
        graph.adjacency_list, bt_start, bt_dest, blocked_pairs
    )

    results["backtracking"] = {
        "start": bt_start,
        "destination": bt_dest,
        "blocked_corridor": bt_blocked_raw,
        "blocked_pairs": list(blocked_pairs),
        "route": bt_trace_res["route"],
        "found": bt_trace_res["found"],
        "trace": bt_trace_res["trace"],
        "all_routes": all_viable_routes
    }

    return render_template("algorithm_lab.html", results=results)


# ============================================================
# GREEDY DISPATCH ROUTE FOR EMERGENCY MODULE
# ============================================================

@app.route("/emergencies/assign-nearest/<int:emergency_id>", methods=["POST"])
def assign_nearest_team(emergency_id):
    """
    Operational integration of Greedy Algorithm into the Emergency Management module:
    Finds the closest available rescue team, updates the emergency request with the assigned
    team, sets the team to Deployed, and logs to the rescue history Stack.
    """
    emergency = fetch_one("SELECT * FROM emergency_requests WHERE id = %s", (emergency_id,))
    if not emergency:
        flash("Emergency request not found.", "error")
        return redirect(url_for("emergencies"))

    teams = fetch_all("SELECT * FROM rescue_teams") or []
    result = GreedyAlgorithm.select_rescue_team(teams, emergency.get("location"))
    selected = result.get("selected_team")

    if not selected:
        flash("No available rescue teams found to dispatch to this emergency site.", "error")
        return redirect(url_for("emergencies"))

    team_name = selected.get("team_name")
    team_id = selected.get("id")
    dist = result.get("distance_km")

    # Update emergency record
    execute_query(
        "UPDATE emergency_requests SET assigned_team = %s, status = 'Dispatched' WHERE id = %s",
        (team_name, emergency_id)
    )
    # Mark team deployed
    execute_query(
        "UPDATE rescue_teams SET status = 'Deployed' WHERE id = %s",
        (team_id,)
    )

    rescue_history.push({
        "action": "Greedy Team Dispatched",
        "detail": f"{team_name} assigned to {emergency.get('request_code')} at {emergency.get('location')} ({dist} km away)"
    })

    flash(f"Greedy Algorithm: Dispatched nearest unit {team_name} ({dist} km away) to {emergency.get('request_code')}!", "success")
    return redirect(url_for("emergencies"))


# ============================================================
# USER REGISTRATION
# ============================================================

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not all([full_name, email, username, password, confirm_password]):
            flash("Please complete all fields.", "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return render_template("register.html")

        existing_user = fetch_all(
            "SELECT id FROM users WHERE email = %s OR username = %s",
            (email, username)
        )

        if existing_user is None:
            flash("Database error. Please try again.", "error")
            return render_template("register.html")

        if existing_user:
            flash("Email or username is already registered.", "error")
            return render_template("register.html")

        password_hash = generate_password_hash(password)

        success = execute_query(
            """
            INSERT INTO users (full_name, email, username, password_hash)
            VALUES (%s, %s, %s, %s)
            """,
            (full_name, email, username, password_hash)
        )

        if success:
            rescue_history.push({
                "action": "New user registered",
                "detail": f"{username} ({email})"
            })
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))

        flash("Registration failed. Please try again.", "error")

    return render_template("register.html")


# ============================================================
# USER LOGIN
# ============================================================

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username_or_email = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user_rows = fetch_all(
            """
            SELECT id, full_name, username, password_hash
            FROM users
            WHERE username = %s OR email = %s
            LIMIT 1
            """,
            (username_or_email, username_or_email.lower())
        )

        if user_rows:
            user = user_rows[0]

            if check_password_hash(user["password_hash"], password):
                session.clear()
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                session["full_name"] = user["full_name"]

                rescue_history.push({
                    "action": "User logged in",
                    "detail": f"{user['username']} started session"
                })

                flash(f"Welcome back, {user['full_name']}!", "success")
                return redirect(url_for("dashboard"))

        flash("Invalid username/email or password.", "error")

    return render_template("login.html")


# ============================================================
# USER LOGOUT
# ============================================================

@app.route("/logout")
def logout():
    uname = session.get("username", "User")
    rescue_history.push({
        "action": "User logged out",
        "detail": f"{uname} ended session"
    })
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":
    app.run(debug=True)
