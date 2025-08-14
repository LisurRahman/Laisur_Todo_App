# 🚀 Laisur Todo - Professional Todo Application

A feature-rich, professional todo application built with Flask and modern web technologies.

## ✨ Features

### 🎯 Core Todo Features
- **Task Categories**: Organize tasks by Work 💼, Personal 👤, Shopping 🛒, Health 🏥, Learning 📚, or Other 📌
- **Priority Levels**: Set High 🔴, Medium 🟡, or Low 🟢 priority for each task
- **Due Dates**: Set deadlines and get overdue notifications
- **Task Status**: Track progress with Todo 📋, In Progress 🔄, or Done ✅
- **Subtasks**: Break down complex tasks into manageable subtasks with individual completion tracking

### 🔍 Advanced Management
- **Smart Filtering**: Filter by status, category, priority, or search text
- **Real-time Search**: Find tasks quickly with instant search
- **Task Statistics**: View total, completed, pending, and overdue task counts
- **Priority Sorting**: Tasks automatically sorted by priority and creation date

### 🎨 User Experience
- **Modern UI**: Beautiful gradient design with smooth animations
- **Dark Mode**: Toggle between light and dark themes
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Professional Icons**: Font Awesome icons for better visual appeal

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.7+
- Flask
- SQLite3

### Quick Start
1. **Clone or download** the project files
2. **Install dependencies**:
   ```bash
   pip install flask
   ```
3. **Run the application**:
   ```bash
   python todo.py
   ```
4. **Open your browser** and go to `http://localhost:5000`

### Database Migration (if upgrading from old version)
If you have an existing database, run the migration script:
```bash
python migrate_db.py
```

## 📱 How to Use

### Creating Tasks
1. **Enter task description** in the main input field
2. **Select a category** from the dropdown (required)
3. **Choose priority level** (defaults to Medium)
4. **Set due date** (optional)
5. **Add subtasks** (optional) - click the + button to add multiple subtasks
6. **Click "Add Task"** to save

### Managing Tasks
- **Change Status**: Use the status dropdown to mark tasks as Todo, In Progress, or Done
- **Edit Tasks**: Click on task text to edit inline
- **Toggle Subtasks**: Click the list icon to show/hide subtasks
- **Delete Tasks**: Click the trash icon to remove tasks

### Filtering & Search
- **Show Filters**: Click the filter icon in the header
- **Filter by**: Status, Category, Priority
- **Search**: Type in the search box to find specific tasks
- **Clear Filters**: Click "Clear Filters" to reset all filters

### Task Organization
- **Priority Order**: High priority tasks appear first
- **Visual Indicators**: Color-coded priority badges and category icons
- **Progress Tracking**: See completion status for main tasks and subtasks
- **Overdue Alerts**: Tasks past due date are highlighted in red

## 🗄️ Database Structure

### Users Table
- `id`: Unique user identifier
- `username`: User's login name
- `password`: User's password (hashed in production)
- `created_at`: Account creation timestamp

### Tasks Table
- `id`: Unique task identifier
- `user_id`: Reference to user who owns the task
- `task`: Task description text
- `category`: Task category (work, personal, shopping, etc.)
- `priority`: Priority level (high, medium, low)
- `due_date`: Optional deadline date
- `status`: Current status (todo, in-progress, done)
- `subtasks`: JSON array of subtask objects
- `created_at`: Task creation timestamp
- `updated_at`: Last modification timestamp

## 🔧 API Endpoints

### Authentication
- `POST /` - User login
- `POST /signup` - User registration
- `GET /logout` - User logout

### Tasks
- `GET /tasks` - Get all user tasks
- `POST /add` - Create new task
- `PUT /edit/<id>` - Update task
- `DELETE /delete/<id>` - Delete task
- `GET /tasks/stats` - Get task statistics
- `GET /tasks/search` - Search tasks

## 🎨 Customization

### Adding New Categories
Edit the HTML file to add new categories:
```html
<option value="new-category">🆕 New Category</option>
```

### Modifying Priority Levels
Update the priority options in the HTML:
```html
<option value="urgent">🚨 Urgent</option>
```

### Changing Colors
Modify the CSS variables in `static/todo.css` to change the color scheme.

## 🚀 Future Enhancements

- **Task Templates**: Save and reuse common task patterns
- **Recurring Tasks**: Set tasks to repeat daily, weekly, or monthly
- **Task Sharing**: Collaborate with team members
- **Export/Import**: Backup and restore task data
- **Mobile App**: Native mobile applications
- **Cloud Sync**: Sync across multiple devices
- **Notifications**: Email and push notifications for due dates

## 🐛 Troubleshooting

### Common Issues
1. **Database errors**: Run the migration script or delete `todo.db` to start fresh
2. **Tasks not loading**: Check if you're logged in and the session is valid
3. **Styling issues**: Ensure `static/todo.css` is accessible
4. **Port conflicts**: Change the port in `todo.py` if 5000 is busy

### Performance Tips
- Keep subtasks under 10 per main task for best performance
- Use categories to organize related tasks
- Archive completed tasks periodically

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests to improve the application.

---

**Made with ❤️ for productive task management!** 