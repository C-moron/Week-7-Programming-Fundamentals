import sqlite3


# Function 1
def create_connection(db_file):
    """Open (or create) the SQLite database file and return the connection.
    Returns None if the connection fails."""
    try:
        conn = sqlite3.connect(db_file)
        return conn
    except sqlite3.Error as e:
        print(f"Error connecting to database '{db_file}': {e}")
        return None


# Function 2
def setup_database(conn):
    """Create the tasks table if it does not already exist."""
    sql = """
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        priority TEXT DEFAULT 'Medium',
        status TEXT DEFAULT 'Pending',
        due_date TEXT,
        project_id INTEGER
    )
    """
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error creating tasks table: {e}")


# Function 3
def add_task(conn, title, description, priority, due_date):
    """Insert a new task and return its id, or None on failure."""
    sql = """
    INSERT INTO tasks (title, description, priority, due_date, project_id)
    VALUES (?, ?, ?, ?, ?)
    """
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (title, description, priority, due_date, None))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.Error as e:
        print(f"Error adding task: {e}")
        return None


# Function 4
def get_all_tasks(conn):
    """Return all tasks ordered by priority, then due date.
    Returns an empty list on error or if there are no rows."""
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks ORDER BY priority, due_date")
        return cursor.fetchall()
    except sqlite3.Error as e:
        print(f"Error retrieving tasks: {e}")
        return []


# Function 5
def get_tasks_by_status(conn, status):
    """Return all tasks with the given status, ordered by priority."""
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM tasks WHERE status = ? ORDER BY priority",
            (status,),
        )
        return cursor.fetchall()
    except sqlite3.Error as e:
        print(f"Error retrieving tasks with status '{status}': {e}")
        return []


# Function 6
def update_task_status(conn, task_id, new_status):
    """Update a task's status. Returns True if a row was changed."""
    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE tasks SET status = ? WHERE id = ?",
            (new_status, task_id),
        )
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as e:
        print(f"Error updating task {task_id}: {e}")
        return False


# Function 7
def delete_task(conn, task_id):
    """Delete a task by id. Returns True if a row was deleted."""
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as e:
        print(f"Error deleting task {task_id}: {e}")
        return False


# Function 8
def display_tasks(tasks):
    """Print task tuples as a formatted, aligned table.

    Row layout (SELECT * order):
    (id, title, description, priority, status, due_date, project_id)
    """
    if not tasks:
        print("No tasks found.")
        return

    print(f"{'ID':<3} {'Title':<25} {'Priority':<9} {'Status':<11} {'Due Date':<10}")
    print(f"{'-' * 3} {'-' * 25} {'-' * 9} {'-' * 11} {'-' * 10}")

    for row in tasks:
        task_id, title, _description, priority, status, due_date, _project_id = row

        if len(title) > 25:
            title = title[:25]

        due_date = due_date if due_date else "-"

        print(f"{task_id:<3} {title:<25} {priority:<9} {status:<11} {due_date:<10}")


# Main Program
if __name__ == "__main__":
    # 1. Connect to the database
    conn = create_connection("tasks.db")
    if conn is None:
        print("Error: could not connect to the database. Exiting.")
        raise SystemExit(1)

    # 2. Make sure the table exists
    setup_database(conn)

    # 3. Add six tasks with a mix of priorities and due dates
    tasks_to_add = [
        ("Fix login bug",            "Users can't log in on mobile", "High",   "2026-12-15"),
        ("Write project proposal",   "Draft for Q1 planning",        "Medium", "2026-12-20"),
        ("Update resume",            "Add recent projects",          "Low",    "2027-01-05"),
        ("Prepare team presentation", "Sprint review slides",        "Medium", "2026-12-18"),
        ("Pay electricity bill",     "Due at end of month",          "High",   "2026-12-10"),
        ("Organize desk",            None,                           "Low",    None),
    ]

    task_ids = []
    for title, description, priority, due_date in tasks_to_add:
        new_id = add_task(conn, title, description, priority, due_date)
        task_ids.append(new_id)
        print(f"Task added with ID: {new_id}")

    update_task_status(conn, task_ids[4], "Done")
    update_task_status(conn, task_ids[3], "In Progress")

    # 4. Display all tasks
    print("\n=== All Tasks ===")
    display_tasks(get_all_tasks(conn))

    # 5. Display only Pending tasks
    print("\n=== Pending Tasks ===")
    display_tasks(get_tasks_by_status(conn, "Pending"))

    # 6. Update one task to "In Progress"
    print()
    task_to_update = task_ids[0]
    updated = update_task_status(conn, task_to_update, "In Progress")
    if updated:
        print(f"Status updated for task {task_to_update}: {updated}")
    else:
        print(f"Task {task_to_update} not found, status not updated.")

    # 7. Delete one task
    task_to_delete = task_ids[5]
    deleted = delete_task(conn, task_to_delete)
    if deleted:
        print(f"Task {task_to_delete} deleted: {deleted}")
    else:
        print(f"Task {task_to_delete} not found, nothing deleted.")

    # 8. Display all tasks one final time
    print("\n=== Final Tasks ===")
    display_tasks(get_all_tasks(conn))

    # 9. Close the connection
    conn.close()