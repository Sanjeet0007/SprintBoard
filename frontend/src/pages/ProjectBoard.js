import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useSocket } from '../App';
import axios from 'axios';
import { toast } from 'sonner';
import Navbar from '../components/Navbar';
import CommandPalette from '../components/CommandPalette';
import KanbanBoard from '../components/KanbanBoard';
import TaskList from '../components/TaskList';
import CreateTaskDialog from '../components/CreateTaskDialog';
import TaskDetailDialog from '../components/TaskDetailDialog';
import { Button } from '../components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Plus, LayoutGrid, List, BarChart3 } from 'lucide-react';

export default function ProjectBoard() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const socket = useSocket();
  const [project, setProject] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [createDialogOpen, setCreateDialogOpen] = useState(false);
  const [selectedTask, setSelectedTask] = useState(null);
  const [view, setView] = useState('board');

  useEffect(() => {
    fetchData();
  }, [projectId]);

  useEffect(() => {
    if (socket && projectId) {
      socket.emit('join_project', { project_id: projectId });

      socket.on('task_created', (task) => {
        setTasks((prev) => [...prev, task]);
        toast.success('New task created');
      });

      socket.on('task_updated', (updatedTask) => {
        setTasks((prev) =>
          prev.map((t) => (t.id === updatedTask.id ? updatedTask : t))
        );
      });

      socket.on('task_deleted', (data) => {
        setTasks((prev) => prev.filter((t) => t.id !== data.id));
        toast.info('Task deleted');
      });

      return () => {
        socket.emit('leave_project', { project_id: projectId });
        socket.off('task_created');
        socket.off('task_updated');
        socket.off('task_deleted');
      };
    }
  }, [socket, projectId]);

  const fetchData = async () => {
    try {
      const [projectRes, tasksRes, usersRes] = await Promise.all([
        axios.get(`/projects/${projectId}`),
        axios.get(`/projects/${projectId}/tasks`),
        axios.get('/users'),
      ]);
      setProject(projectRes.data);
      setTasks(tasksRes.data);
      setUsers(usersRes.data);
    } catch (error) {
      toast.error('Failed to load project data');
    } finally {
      setLoading(false);
    }
  };

  const handleTaskCreated = (newTask) => {
    setTasks([...tasks, newTask]);
  };

  const handleTaskUpdated = (updatedTask) => {
    setTasks(tasks.map((t) => (t.id === updatedTask.id ? updatedTask : t)));
  };

  const handleTaskDeleted = (taskId) => {
    setTasks(tasks.filter((t) => t.id !== taskId));
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
        <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      <Navbar />
      <CommandPalette projects={[project]} />

      <div className="max-w-[1800px] mx-auto px-6 py-6">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-4">
            <div className="w-14 h-14 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-xl flex items-center justify-center text-white font-bold text-xl shadow-lg">
              {project?.key}
            </div>
            <div>
              <h1 className="text-3xl font-bold text-slate-900">{project?.name}</h1>
              {project?.description && (
                <p className="text-slate-600">{project.description}</p>
              )}
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Button
              onClick={() => navigate(`/projects/${projectId}/analytics`)}
              variant="outline"
              className="h-10 px-4 rounded-xl border-slate-300"
            >
              <BarChart3 className="w-4 h-4 mr-2" />
              Analytics
            </Button>
            <Button
              data-testid="create-task-btn"
              onClick={() => setCreateDialogOpen(true)}
              className="bg-blue-500 hover:bg-blue-600 text-white font-semibold px-5 h-10 rounded-xl shadow-lg shadow-blue-500/30"
            >
              <Plus className="w-4 h-4 mr-2" />
              Create Task
            </Button>
          </div>
        </div>

        <Tabs value={view} onValueChange={setView} className="w-full">
          <TabsList className="glass mb-6 p-1 h-11">
            <TabsTrigger
              value="board"
              data-testid="board-view-tab"
              className="px-6 h-9 rounded-lg data-[state=active]:bg-blue-500 data-[state=active]:text-white font-medium"
            >
              <LayoutGrid className="w-4 h-4 mr-2" />
              Board
            </TabsTrigger>
            <TabsTrigger
              value="list"
              data-testid="list-view-tab"
              className="px-6 h-9 rounded-lg data-[state=active]:bg-blue-500 data-[state=active]:text-white font-medium"
            >
              <List className="w-4 h-4 mr-2" />
              List
            </TabsTrigger>
          </TabsList>

          <TabsContent value="board" className="mt-0">
            <KanbanBoard
              tasks={tasks}
              users={users}
              onTaskClick={setSelectedTask}
              onTaskUpdate={handleTaskUpdated}
            />
          </TabsContent>

          <TabsContent value="list" className="mt-0">
            <TaskList
              tasks={tasks}
              users={users}
              onTaskClick={setSelectedTask}
            />
          </TabsContent>
        </Tabs>
      </div>

      <CreateTaskDialog
        open={createDialogOpen}
        onOpenChange={setCreateDialogOpen}
        projectId={projectId}
        users={users}
        onTaskCreated={handleTaskCreated}
      />

      <TaskDetailDialog
        task={selectedTask}
        users={users}
        onClose={() => setSelectedTask(null)}
        onTaskUpdated={handleTaskUpdated}
        onTaskDeleted={handleTaskDeleted}
      />
    </div>
  );
}