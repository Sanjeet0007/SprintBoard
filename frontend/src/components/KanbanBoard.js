import { useState } from 'react';
import axios from 'axios';
import { toast } from 'sonner';
import { AlertCircle, Clock, CheckCircle, FileSearch } from 'lucide-react';

const COLUMNS = [
  { id: 'todo', label: 'To Do', icon: AlertCircle, color: 'slate' },
  { id: 'in_progress', label: 'In Progress', icon: Clock, color: 'blue' },
  { id: 'review', label: 'Review', icon: FileSearch, color: 'amber' },
  { id: 'done', label: 'Done', icon: CheckCircle, color: 'green' },
];

const PRIORITY_STYLES = {
  low: 'priority-low',
  medium: 'priority-medium',
  high: 'priority-high',
  urgent: 'priority-urgent',
};

export default function KanbanBoard({ tasks, users, onTaskClick, onTaskUpdate }) {
  const [draggedTask, setDraggedTask] = useState(null);

  const getUserById = (userId) => users.find((u) => u.id === userId);

  const handleDragStart = (e, task) => {
    setDraggedTask(task);
    e.dataTransfer.effectAllowed = 'move';
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
  };

  const handleDrop = async (e, status) => {
    e.preventDefault();
    if (!draggedTask || draggedTask.status === status) {
      setDraggedTask(null);
      return;
    }

    try {
      const response = await axios.patch(`/tasks/${draggedTask.id}`, { status });
      onTaskUpdate(response.data);
      toast.success('Task status updated');
    } catch (error) {
      toast.error('Failed to update task');
    } finally {
      setDraggedTask(null);
    }
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {COLUMNS.map((column) => {
        const columnTasks = tasks.filter((t) => t.status === column.id);
        const Icon = column.icon;

        return (
          <div
            key={column.id}
            data-testid={`kanban-column-${column.id}`}
            onDragOver={handleDragOver}
            onDrop={(e) => handleDrop(e, column.id)}
            className="glass rounded-2xl p-4 min-h-[600px]"
          >
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <Icon className={`w-5 h-5 text-${column.color}-500`} />
                <h3 className="font-bold text-slate-900">{column.label}</h3>
              </div>
              <span className="text-sm font-semibold text-slate-500 bg-slate-100 px-2 py-1 rounded-full">
                {columnTasks.length}
              </span>
            </div>

            <div className="space-y-3">
              {columnTasks.map((task) => {
                const assignee = getUserById(task.assignee_id);
                return (
                  <div
                    key={task.id}
                    data-testid={`task-card-${task.id}`}
                    draggable
                    onDragStart={(e) => handleDragStart(e, task)}
                    onClick={() => onTaskClick(task)}
                    className="bg-white rounded-xl p-4 shadow-sm hover:shadow-md cursor-pointer border border-slate-200 transition-shadow"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <h4 className="font-semibold text-slate-900 text-sm line-clamp-2 flex-1">
                        {task.title}
                      </h4>
                      <span
                        className={`text-xs px-2 py-1 rounded-full font-medium ml-2 ${PRIORITY_STYLES[task.priority]}`}
                      >
                        {task.priority}
                      </span>
                    </div>

                    {task.description && (
                      <p className="text-xs text-slate-600 mb-3 line-clamp-2">
                        {task.description}
                      </p>
                    )}

                    {task.labels && task.labels.length > 0 && (
                      <div className="flex flex-wrap gap-1 mb-3">
                        {task.labels.map((label, idx) => (
                          <span
                            key={idx}
                            className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded-full"
                          >
                            {label}
                          </span>
                        ))}
                      </div>
                    )}

                    <div className="flex items-center justify-between">
                      {assignee ? (
                        <div className="flex items-center gap-2">
                          <img
                            src={assignee.avatar}
                            alt={assignee.name}
                            className="w-6 h-6 rounded-full"
                          />
                          <span className="text-xs text-slate-600">{assignee.name}</span>
                        </div>
                      ) : (
                        <span className="text-xs text-slate-400">Unassigned</span>
                      )}
                      {task.due_date && (
                        <span className="text-xs text-slate-500">
                          {new Date(task.due_date).toLocaleDateString()}
                        </span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        );
      })}
    </div>
  );
}