# Task Tracker MCP Server

A production-ready Model Context Protocol (MCP) server for managing tasks that integrates seamlessly with Claude Desktop and other MCP clients. This server allows you to create, update, delete, search, and track tasks directly through Claude, making it easy to manage your daily workflow and plan your day.

## 🎯 Concept

The Task Tracker MCP Server provides a set of tools that Claude can use to help you manage tasks. Instead of manually tracking tasks in separate applications, you can simply ask Claude to:

- Create new tasks with priorities, due dates, and tags
- Update task status and details
- Search for specific tasks
- Get summaries and statistics
- Filter tasks by status, priority, assignee, or project

All tasks are stored in a local SQLite database, ensuring your data stays private and accessible.

## ✨ Features

- **Full CRUD Operations**: Create, read, update, and delete tasks
- **Rich Task Attributes**: 
  - Title and description
  - Status (pending, in_progress, completed, cancelled)
  - Priority (low, medium, high, urgent)
  - Due dates
  - Tags for categorization
  - Assignee (useful for team/company use)
  - Project grouping
- **Advanced Filtering**: Filter tasks by status, priority, assignee, or project
- **Search Functionality**: Search tasks by title or description
- **Task Statistics**: Get summaries with counts by status, priority, and overdue tasks
- **MCP Compliant**: Follows MCP best practices for reliable Claude Desktop integration

## 📋 Prerequisites

- Python 3.12 or higher
- `uv` package manager (recommended) or `pip`
- Claude Desktop installed (for MCP integration)

## 🚀 Installation

### Step 1: Clone or Navigate to the Project

Navigate to your project directory:

```bash
cd /path/to/your/task_tracker
```

Replace `/path/to/your/task_tracker` with the actual path where you've cloned or created the project.

### Step 2: Install Dependencies

Using `uv` (recommended):

```bash
uv sync
```

Or using `pip`:

```bash
pip install -e .
```

This will install:
- `fastmcp` - MCP server framework
- `pydantic` - Data validation (if needed)

### Step 3: Verify Installation

Test that the server runs:

```bash
uv run python main.py
```

The server should start and wait for MCP client connections. Press `Ctrl+C` to stop it.

## 🔧 Configuration for Claude Desktop

To use this server with Claude Desktop, you need to add it to your Claude Desktop configuration.

### Step 1: Locate Claude Desktop Config

The configuration file location depends on your operating system:

- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

### Step 2: Edit the Configuration

Open `claude_desktop_config.json` and add the following configuration to the `mcpServers` section:

```json
{
  "mcpServers": {
    "Task Tracker": {
      "command": "uv",
      "args": [
        "run",
        "python",
        "/path/to/your/task_tracker/main.py"
      ],
      "cwd": "/path/to/your/task_tracker",
      "transport": "stdio"
    }
  }
}
```

**Important Notes:**
- **Replace `/path/to/your/task_tracker`** with your actual project directory path
- **Windows users**: Use double backslashes (`\\`) in paths, e.g., `C:\\Users\\YourName\\task_tracker\\main.py`
- **macOS/Linux users**: Use forward slashes (`/`), e.g., `/home/username/task_tracker/main.py`
- **Path examples**:
  - Windows: `"C:\\Users\\YourName\\task_tracker\\main.py"`
  - macOS: `"/Users/YourName/task_tracker/main.py"`
  - Linux: `"/home/username/task_tracker/main.py"`
- If you're not using `uv`, replace the `command` and `args` accordingly:
  ```json
  "command": "python",
  "args": ["/path/to/your/task_tracker/main.py"]
  ```

### Step 3: Restart Claude Desktop

After saving the configuration file:
1. Completely close Claude Desktop (not just the window)
2. Reopen Claude Desktop
3. The Task Tracker server should now be connected

### Step 4: Verify Connection

In Claude Desktop, you should see the Task Tracker server listed in the MCP servers section. You can now start using task management commands with Claude!

## 💻 Local Development

### Running the Server Locally

To run the server for testing or development:

```bash
uv run python main.py
```

The server will start and wait for MCP client connections via stdio.

### Database Location

The SQLite database (`tasks.db`) is created automatically in the project directory when you first use the server.

## 📖 Usage Examples

Once connected to Claude Desktop, you can interact with tasks through natural language:

### Creating Tasks

```
"Create a task to review the quarterly report with high priority, due tomorrow"
"Add a task: Fix bug in login module, assign it to John, tag it as 'urgent' and 'backend'"
```

### Managing Tasks

```
"Show me all pending tasks"
"List all high priority tasks assigned to me"
"Update task 5 to completed status"
"Search for tasks related to 'authentication'"
```

### Getting Insights

```
"Give me a summary of all tasks"
"Show me overdue tasks"
"How many tasks are in progress?"
```

## 🛠️ Available Tools

The server provides the following MCP tools:

1. **`create_task`** - Create a new task with optional metadata
2. **`get_task`** - Retrieve a specific task by ID
3. **`update_task`** - Update task properties
4. **`delete_task`** - Delete a task
5. **`list_tasks`** - List tasks with optional filters
6. **`search_tasks`** - Search tasks by title or description
7. **`get_task_summary`** - Get statistics and summaries

## 📁 Project Structure

```
task_tracker/
├── main.py              # MCP server implementation
├── schema.py            # Task data models and SQL schema
├── database.py          # (Not used - direct SQLite in main.py)
├── pyproject.toml       # Project dependencies
├── tasks.db             # SQLite database (auto-created)
└── README.md            # This file
```

## 🔍 Troubleshooting

### Server Not Connecting

1. **Check the configuration path**: Ensure the path in `claude_desktop_config.json` is correct
2. **Verify Python environment**: Make sure `uv` or `python` is in your PATH
3. **Check logs**: Look at Claude Desktop logs in `%APPDATA%\Claude\logs\` for error messages
4. **Test manually**: Run `uv run python main.py` to ensure the server starts without errors

### Database Issues

- The database is created automatically on first use
- If you need to reset: Delete `tasks.db` and restart the server
- Database location: Same directory as `main.py`

### Common Errors

- **"Server disconnected"**: Check that the command path in config is correct
- **"Module not found"**: Run `uv sync` or `pip install -e .` to install dependencies
- **"Permission denied"**: Ensure the project directory is accessible

## 🎓 How It Works

1. **MCP Protocol**: The server communicates with Claude Desktop using the Model Context Protocol over stdio
2. **FastMCP Framework**: Uses FastMCP to handle MCP protocol details
3. **SQLite Database**: Tasks are stored locally in a SQLite database for fast, reliable access
4. **Synchronous Operations**: All database operations are synchronous (following MCP best practices) and execute after the MCP handshake

## 📝 License

This project is open source and available for personal and commercial use.

## 🤝 Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## 📧 Support

For issues or questions, please check the troubleshooting section or open an issue in the repository.

---

**Happy Task Tracking! 🎯**

