"""
Database module for task tracker using aiosqlite.
"""
import aiosqlite
import json
from datetime import datetime
from typing import Optional, List

from schema import Task, TaskStatus, TaskPriority, TASKS_TABLE_SCHEMA, TASKS_INDEXES


class TaskDatabase:
    """Database handler for tasks using aiosqlite."""
    
    def __init__(self, db_path: str = "tasks.db"):
        """
        Initialize the database.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self._initialized = False
    
    async def initialize(self):
        """Initialize the database and create tables if they don't exist."""
        if self._initialized:
            return
        
        async with aiosqlite.connect(self.db_path) as db:
            # Create tasks table
            await db.execute(TASKS_TABLE_SCHEMA)
            
            # Create indexes
            for index_sql in TASKS_INDEXES:
                await db.execute(index_sql)
            
            await db.commit()
        
        self._initialized = True
    
    async def create_task(self, task: Task) -> Task:
        """
        Create a new task in the database.
        
        Args:
            task: Task object to create
            
        Returns:
            Created task with ID assigned
        """
        now = datetime.now()
        task.created_at = now
        task.updated_at = now
        
        tags_json = json.dumps(task.tags) if task.tags else None
        due_date_str = task.due_date.isoformat() if task.due_date else None
        
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT INTO tasks (title, description, status, priority, due_date, 
                                 tags, assignee, project, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task.title,
                    task.description,
                    task.status.value,
                    task.priority.value,
                    due_date_str,
                    tags_json,
                    task.assignee,
                    task.project,
                    task.created_at.isoformat(),
                    task.updated_at.isoformat(),
                )
            )
            await db.commit()
            task.id = cursor.lastrowid
        
        return task
    
    async def get_task(self, task_id: int) -> Optional[Task]:
        """
        Get a task by ID.
        
        Args:
            task_id: ID of the task to retrieve
            
        Returns:
            Task object or None if not found
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return self._row_to_task(row)
                return None
    
    async def update_task(self, task: Task) -> Optional[Task]:
        """
        Update an existing task.
        
        Args:
            task: Task object with updated information
            
        Returns:
            Updated task or None if not found
        """
        if task.id is None:
            return None
        
        task.updated_at = datetime.now()
        
        # If status is being changed to completed, set completed_at
        if task.status == TaskStatus.COMPLETED:
            existing_task = await self.get_task(task.id)
            if existing_task and existing_task.status != TaskStatus.COMPLETED:
                task.completed_at = datetime.now()
        
        tags_json = json.dumps(task.tags) if task.tags else None
        due_date_str = task.due_date.isoformat() if task.due_date else None
        completed_at_str = task.completed_at.isoformat() if task.completed_at else None
        
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                UPDATE tasks 
                SET title = ?, description = ?, status = ?, priority = ?, 
                    due_date = ?, tags = ?, assignee = ?, project = ?, 
                    updated_at = ?, completed_at = ?
                WHERE id = ?
                """,
                (
                    task.title,
                    task.description,
                    task.status.value,
                    task.priority.value,
                    due_date_str,
                    tags_json,
                    task.assignee,
                    task.project,
                    task.updated_at.isoformat(),
                    completed_at_str,
                    task.id,
                )
            )
            await db.commit()
            
            if cursor.rowcount == 0:
                return None
        
        return task
    
    async def delete_task(self, task_id: int) -> bool:
        """
        Delete a task by ID.
        
        Args:
            task_id: ID of the task to delete
            
        Returns:
            True if task was deleted, False if not found
        """
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,)
            )
            await db.commit()
            return cursor.rowcount > 0
    
    async def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        assignee: Optional[str] = None,
        project: Optional[str] = None,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> List[Task]:
        """
        List tasks with optional filters.
        
        Args:
            status: Filter by status
            priority: Filter by priority
            assignee: Filter by assignee
            project: Filter by project
            limit: Maximum number of tasks to return
            offset: Number of tasks to skip
            
        Returns:
            List of Task objects
        """
        query = "SELECT * FROM tasks WHERE 1=1"
        params = []
        
        if status:
            query += " AND status = ?"
            params.append(status.value)
        
        if priority:
            query += " AND priority = ?"
            params.append(priority.value)
        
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
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return [self._row_to_task(row) for row in rows]
    
    async def search_tasks(self, search_term: str) -> List[Task]:
        """
        Search tasks by title or description.
        
        Args:
            search_term: Search term to match against title and description
            
        Returns:
            List of matching Task objects
        """
        search_pattern = f"%{search_term}%"
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                """
                SELECT * FROM tasks 
                WHERE title LIKE ? OR description LIKE ?
                ORDER BY created_at DESC
                """,
                (search_pattern, search_pattern)
            ) as cursor:
                rows = await cursor.fetchall()
                return [self._row_to_task(row) for row in rows]
    
    def _row_to_task(self, row: aiosqlite.Row) -> Task:
        """Convert a database row to a Task object."""
        tags = json.loads(row["tags"]) if row["tags"] else None
        
        return Task(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            status=TaskStatus(row["status"]),
            priority=TaskPriority(row["priority"]),
            due_date=datetime.fromisoformat(row["due_date"]) if row["due_date"] else None,
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
            updated_at=datetime.fromisoformat(row["updated_at"]) if row["updated_at"] else None,
            tags=tags,
            assignee=row["assignee"],
            project=row["project"],
            completed_at=datetime.fromisoformat(row["completed_at"]) if row["completed_at"] else None,
        )

