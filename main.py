"""
Task Tracker MCP Server
Production-ready MCP server for managing tasks via Claude and other MCP clients.
"""

import os
import sqlite3
import json
from datetime import datetime
from typing import Optional, List

from fastmcp import FastMCP

from schema import TaskStatus, TaskPriority, TASKS_TABLE_SCHEMA, TASKS_INDEXES

# -------------------------------------------------------------------
# MCP SERVER INITIALIZATION
# -------------------------------------------------------------------

DB_PATH = os.path.join(os.path.dirname(__file__), "tasks.db")
mcp = FastMCP("task-tracker")


def init_db():
    """Initialize database schema."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(TASKS_TABLE_SCHEMA)
        for index_sql in TASKS_INDEXES:
            conn.execute(index_sql)


init_db()


# -------------------------------------------------------------------
# MCP TOOLS
# -------------------------------------------------------------------

@mcp.tool()
def create_task(
    title: str,
    description: Optional[str] = None,
    priority: str = "medium",
    due_date: Optional[str] = None,
    tags: Optional[List[str]] = None,
    assignee: Optional[str] = None,
    project: Optional[str] = None,
) -> dict:
    """Create a new task."""
    now = datetime.now().isoformat()
    tags_json = json.dumps(tags) if tags else None
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            INSERT INTO tasks (title, description, status, priority, due_date, 
                             tags, assignee, project, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                description,
                TaskStatus.PENDING.value,
                TaskPriority(priority.lower()).value,
                due_date,
                tags_json,
                assignee,
                project,
                now,
                now,
            )
        )
        conn.commit()
        task_id = cursor.lastrowid
    
    return {
        "id": task_id,
        "title": title,
        "description": description,
        "status": TaskStatus.PENDING.value,
        "priority": TaskPriority(priority.lower()).value,
        "due_date": due_date,
        "tags": tags or [],
        "assignee": assignee,
        "project": project,
        "created_at": now,
        "updated_at": now,
    }


@mcp.tool()
def get_task(task_id: int) -> dict:
    """Fetch a task by ID."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        )
        row = cursor.fetchone()
        if row:
            tags = json.loads(row["tags"]) if row["tags"] else []
            return {
                "id": row["id"],
                "title": row["title"],
                "description": row["description"],
                "status": row["status"],
                "priority": row["priority"],
                "due_date": row["due_date"],
                "tags": tags,
                "assignee": row["assignee"],
                "project": row["project"],
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
                "completed_at": row["completed_at"],
            }
        return {"error": "Task not found"}


@mcp.tool()
def update_task(
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    due_date: Optional[str] = None,
    tags: Optional[List[str]] = None,
    assignee: Optional[str] = None,
    project: Optional[str] = None,
) -> dict:
    """Update an existing task."""
    # First, get the current task
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        if not row:
            return {"error": "Task not found"}
        
        # Build update query dynamically
        updates = []
        params = []
        
        if title is not None:
            updates.append("title = ?")
            params.append(title)
        if description is not None:
            updates.append("description = ?")
            params.append(description)
        if status is not None:
            updates.append("status = ?")
            params.append(TaskStatus(status.lower()).value)
        if priority is not None:
            updates.append("priority = ?")
            params.append(TaskPriority(priority.lower()).value)
        if due_date is not None:
            updates.append("due_date = ?")
            params.append(due_date)
        if tags is not None:
            updates.append("tags = ?")
            params.append(json.dumps(tags))
        if assignee is not None:
            updates.append("assignee = ?")
            params.append(assignee)
        if project is not None:
            updates.append("project = ?")
            params.append(project)
        
        # Always update updated_at
        updates.append("updated_at = ?")
        params.append(datetime.now().isoformat())
        
        # Set completed_at if status is being changed to completed
        if status and TaskStatus(status.lower()) == TaskStatus.COMPLETED:
            if row["status"] != TaskStatus.COMPLETED.value:
                updates.append("completed_at = ?")
                params.append(datetime.now().isoformat())
        
        if updates:
            params.append(task_id)
            query = f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?"
            conn.execute(query, params)
            conn.commit()
        
        # Return updated task
        cursor = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        updated_row = cursor.fetchone()
        tags = json.loads(updated_row["tags"]) if updated_row["tags"] else []
        return {
            "id": updated_row["id"],
            "title": updated_row["title"],
            "description": updated_row["description"],
            "status": updated_row["status"],
            "priority": updated_row["priority"],
            "due_date": updated_row["due_date"],
            "tags": tags,
            "assignee": updated_row["assignee"],
            "project": updated_row["project"],
            "created_at": updated_row["created_at"],
            "updated_at": updated_row["updated_at"],
            "completed_at": updated_row["completed_at"],
        }


@mcp.tool()
def delete_task(task_id: int) -> dict:
    """Delete a task."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        return {"success": cursor.rowcount > 0}


@mcp.tool()
def list_tasks(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assignee: Optional[str] = None,
    project: Optional[str] = None,
    limit: Optional[int] = None,
    offset: int = 0,
) -> dict:
    """List tasks with optional filters."""
    query = "SELECT * FROM tasks WHERE 1=1"
    params = []
    
    if status:
        query += " AND status = ?"
        params.append(TaskStatus(status.lower()).value)
    if priority:
        query += " AND priority = ?"
        params.append(TaskPriority(priority.lower()).value)
    if assignee:
        query += " AND assignee = ?"
        params.append(assignee)
    if project:
        query += " AND project = ?"
        params.append(project)
    
    query += " ORDER BY created_at DESC"
    
    if limit:
        query += " LIMIT ?"
        params.append(limit)
    if offset:
        query += " OFFSET ?"
        params.append(offset)
    
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(query, params)
        rows = cursor.fetchall()
        
        tasks = []
        for row in rows:
            tags = json.loads(row["tags"]) if row["tags"] else []
            tasks.append({
                "id": row["id"],
                "title": row["title"],
                "description": row["description"],
                "status": row["status"],
                "priority": row["priority"],
                "due_date": row["due_date"],
                "tags": tags,
                "assignee": row["assignee"],
                "project": row["project"],
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
                "completed_at": row["completed_at"],
            })
        
        return {
            "tasks": tasks,
            "count": len(tasks),
        }


@mcp.tool()
def search_tasks(query: str) -> dict:
    """Search tasks by title or description."""
    search_pattern = f"%{query}%"
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            """
            SELECT * FROM tasks 
            WHERE title LIKE ? OR description LIKE ?
            ORDER BY created_at DESC
            """,
            (search_pattern, search_pattern)
        )
        rows = cursor.fetchall()
        
        tasks = []
        for row in rows:
            tags = json.loads(row["tags"]) if row["tags"] else []
            tasks.append({
                "id": row["id"],
                "title": row["title"],
                "description": row["description"],
                "status": row["status"],
                "priority": row["priority"],
                "due_date": row["due_date"],
                "tags": tags,
                "assignee": row["assignee"],
                "project": row["project"],
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
                "completed_at": row["completed_at"],
            })
        
        return {
            "tasks": tasks,
            "count": len(tasks),
        }


@mcp.tool()
def get_task_summary() -> dict:
    """Get task statistics."""
    now = datetime.now().isoformat()
    
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("SELECT * FROM tasks")
        rows = cursor.fetchall()
        
        summary = {
            "total": len(rows),
            "by_status": {},
            "by_priority": {},
            "overdue": 0,
        }
        
        for row in rows:
            # Count by status
            status = row["status"]
            summary["by_status"][status] = summary["by_status"].get(status, 0) + 1
            
            # Count by priority
            priority = row["priority"]
            summary["by_priority"][priority] = summary["by_priority"].get(priority, 0) + 1
            
            # Count overdue
            if row["due_date"] and row["status"] != TaskStatus.COMPLETED.value:
                try:
                    due_date = datetime.fromisoformat(row["due_date"])
                    if due_date < datetime.now():
                        summary["overdue"] += 1
                except (ValueError, TypeError):
                    pass
        
        return summary


# -------------------------------------------------------------------
# ENTRY POINT
# -------------------------------------------------------------------

if __name__ == "__main__":
    mcp.run()
