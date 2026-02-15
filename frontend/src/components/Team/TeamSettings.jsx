import { useState } from 'react';
import { useTeamStore } from '../../stores/teamStore';
import Button from '../Common/Button';
import { Settings } from 'lucide-react';
import toast from 'react-hot-toast';

export default function TeamSettings() {
  const { team, updateTeam, loading } = useTeamStore();
  const [name, setName] = useState(team?.name || '');

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await updateTeam({ name });
      toast.success('Team updated');
    } catch {
      toast.error('Failed to update team');
    }
  };

  if (!team) {
    return (
      <div className="card p-6 text-center">
        <Settings className="w-12 h-12 text-gray-300 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">No Team</h3>
        <p className="text-gray-500 text-sm">Create a team to start collaborating</p>
      </div>
    );
  }

  return (
    <div className="card p-6">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">Team Settings</h3>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Team Name</label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="input-field"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Team Slug</label>
          <input
            type="text"
            value={team.slug}
            className="input-field bg-gray-50"
            disabled
          />
        </div>
        <Button type="submit" loading={loading}>
          Save Changes
        </Button>
      </form>
    </div>
  );
}
