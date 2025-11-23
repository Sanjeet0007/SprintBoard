import { useState, useEffect } from 'react';
import { useAuth } from '../App';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from '../components/ui/button';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '../components/ui/dialog';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Textarea } from '../components/ui/textarea';
import { toast } from 'sonner';
import Navbar from '../components/Navbar';
import CommandPalette from '../components/CommandPalette';
import { Plus, FolderKanban, Users, Calendar } from 'lucide-react';

export default function Dashboard() {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [name, setName] = useState('');
  const [key, setKey] = useState('');
  const [description, setDescription] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchProjects();
  }, []);

  const fetchProjects = async () => {
    try {
      const response = await axios.get('/projects');
      setProjects(response.data);
    } catch (error) {
      toast.error('Failed to load projects');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateProject = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post('/projects', { name, key, description });
      setProjects([...projects, response.data]);
      toast.success('Project created successfully!');
      setDialogOpen(false);
      setName('');
      setKey('');
      setDescription('');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to create project');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      <Navbar />
      <CommandPalette projects={projects} />

      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-4xl font-bold text-slate-900 mb-2">Projects</h1>
            <p className="text-slate-600 text-lg">Manage and collaborate on your team projects</p>
          </div>
          <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
            <DialogTrigger asChild>
              <Button
                data-testid="create-project-btn"
                className="bg-blue-500 hover:bg-blue-600 text-white font-semibold px-6 h-11 rounded-xl shadow-lg shadow-blue-500/30"
              >
                <Plus className="w-5 h-5 mr-2" />
                Create Project
              </Button>
            </DialogTrigger>
            <DialogContent className="sm:max-w-md">
              <DialogHeader>
                <DialogTitle className="text-2xl font-bold">Create New Project</DialogTitle>
              </DialogHeader>
              <form onSubmit={handleCreateProject} className="space-y-4 mt-4">
                <div className="space-y-2">
                  <Label htmlFor="project-name">Project Name</Label>
                  <Input
                    id="project-name"
                    data-testid="project-name-input"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="My Awesome Project"
                    required
                    className="h-11"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="project-key">Project Key</Label>
                  <Input
                    id="project-key"
                    data-testid="project-key-input"
                    value={key}
                    onChange={(e) => setKey(e.target.value.toUpperCase())}
                    placeholder="MAP"
                    required
                    maxLength={10}
                    className="h-11 uppercase"
                  />
                  <p className="text-xs text-slate-500">A short identifier (e.g., MAP for My Awesome Project)</p>
                </div>
                <div className="space-y-2">
                  <Label htmlFor="project-description">Description (Optional)</Label>
                  <Textarea
                    id="project-description"
                    data-testid="project-description-input"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    placeholder="Brief description of the project..."
                    rows={3}
                  />
                </div>
                <Button
                  type="submit"
                  data-testid="submit-project-btn"
                  className="w-full bg-blue-500 hover:bg-blue-600 h-11 font-semibold"
                >
                  Create Project
                </Button>
              </form>
            </DialogContent>
          </Dialog>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-20">
            <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
          </div>
        ) : projects.length === 0 ? (
          <div className="text-center py-20 glass rounded-3xl">
            <div className="w-24 h-24 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-6">
              <FolderKanban className="w-12 h-12 text-blue-500" />
            </div>
            <h3 className="text-2xl font-bold text-slate-900 mb-2">No projects yet</h3>
            <p className="text-slate-600 mb-6">Create your first project to get started</p>
            <Button
              data-testid="empty-state-create-btn"
              onClick={() => setDialogOpen(true)}
              className="bg-blue-500 hover:bg-blue-600 text-white font-semibold px-6 h-11 rounded-xl"
            >
              <Plus className="w-5 h-5 mr-2" />
              Create Project
            </Button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {projects.map((project) => (
              <div
                key={project.id}
                data-testid={`project-card-${project.id}`}
                onClick={() => navigate(`/projects/${project.id}`)}
                className="glass rounded-2xl p-6 cursor-pointer hover:shadow-xl transition-shadow group"
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-xl flex items-center justify-center text-white font-bold text-lg shadow-lg">
                    {project.key}
                  </div>
                  <div className="text-xs text-slate-500 bg-slate-100 px-3 py-1 rounded-full">
                    {project.members.length} {project.members.length === 1 ? 'member' : 'members'}
                  </div>
                </div>
                <h3 className="text-xl font-bold text-slate-900 mb-2 group-hover:text-blue-600 transition-colors">
                  {project.name}
                </h3>
                {project.description && (
                  <p className="text-slate-600 text-sm line-clamp-2 mb-4">{project.description}</p>
                )}
                <div className="flex items-center gap-4 text-xs text-slate-500 pt-4 border-t border-slate-200">
                  <div className="flex items-center gap-1">
                    <Users className="w-4 h-4" />
                    <span>{project.members.length}</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <Calendar className="w-4 h-4" />
                    <span>{new Date(project.created_at).toLocaleDateString()}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}