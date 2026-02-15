import { useEffect } from 'react';
import { useTeamStore } from '../stores/teamStore';
import TeamSettings from '../components/Team/TeamSettings';
import MemberList from '../components/Team/MemberList';
import Loading from '../components/Common/Loading';

export default function TeamPage() {
  const { team, loading, fetchTeam } = useTeamStore();

  useEffect(() => {
    fetchTeam();
  }, [fetchTeam]);

  if (loading && !team) return <Loading text="Loading team..." fullPage />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Team Management</h1>
        <p className="text-gray-500 text-sm mt-1">Manage your team and workspace settings</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1">
          <TeamSettings />
        </div>
        <div className="lg:col-span-2">
          <MemberList />
        </div>
      </div>
    </div>
  );
}
