import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Command, CommandDialog, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from './ui/command';
import { FolderKanban, Search } from 'lucide-react';

export default function CommandPalette({ projects = [] }) {
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    const down = (e) => {
      if (e.key === 'k' && (e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        setOpen((open) => !open);
      }
    };

    document.addEventListener('keydown', down);
    return () => document.removeEventListener('keydown', down);
  }, []);

  const handleSelect = (projectId) => {
    setOpen(false);
    navigate(`/projects/${projectId}`);
  };

  return (
    <>
      <div className="fixed bottom-6 right-6 z-50">
        <button
          onClick={() => setOpen(true)}
          className="glass px-4 py-2 rounded-xl text-sm text-slate-600 hover:text-slate-900 flex items-center gap-2 shadow-lg"
        >
          <Search className="w-4 h-4" />
          <span className="hidden sm:inline">Press</span>
          <kbd className="px-2 py-1 text-xs bg-slate-200 rounded">
            {navigator.platform.includes('Mac') ? '⌘' : 'Ctrl'}
          </kbd>
          <kbd className="px-2 py-1 text-xs bg-slate-200 rounded">K</kbd>
        </button>
      </div>

      <CommandDialog open={open} onOpenChange={setOpen}>
        <CommandInput placeholder="Search projects..." />
        <CommandList>
          <CommandEmpty>No results found.</CommandEmpty>
          {projects.length > 0 && (
            <CommandGroup heading="Projects">
              {projects.map((project) => (
                <CommandItem
                  key={project.id}
                  onSelect={() => handleSelect(project.id)}
                  className="cursor-pointer"
                >
                  <FolderKanban className="w-4 h-4 mr-2" />
                  <span>{project.name}</span>
                  <span className="ml-auto text-xs text-slate-500">{project.key}</span>
                </CommandItem>
              ))}
            </CommandGroup>
          )}
        </CommandList>
      </CommandDialog>
    </>
  );
}