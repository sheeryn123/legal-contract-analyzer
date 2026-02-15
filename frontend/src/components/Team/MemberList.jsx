import { useState } from 'react';
import { useTeamStore } from '../../stores/teamStore';
import { useAuthStore } from '../../stores/authStore';
import Button from '../Common/Button';
import Badge from '../Common/Badge';
import Modal from '../Common/Modal';
import { UserPlus, Trash2, Shield } from 'lucide-react';
import { format } from 'date-fns';
import toast from 'react-hot-toast';

export default function MemberList() {
  const { members, addMember, updateMemberRole, removeMember, loading } = useTeamStore();
  const { user } = useAuthStore();
  const [showAddModal, setShowAddModal] = useState(false);
  const [email, setEmail] = useState('');
  const [role, setRole] = useState('member');

  const isAdmin = user?.role === 'owner' || user?.role === 'admin';

  const handleAdd = async (e) => {
    e.preventDefault();
    try {
      await addMember(email, role);
      toast.success('Member added');
      setShowAddModal(false);
      setEmail('');
      setRole('member');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to add member');
    }
  };

  const handleRemove = async (memberId, memberName) => {
    if (window.confirm(`Remove ${memberName} from the team?`)) {
      try {
        await removeMember(memberId);
        toast.success('Member removed');
      } catch {
        toast.error('Failed to remove member');
      }
    }
  };

  const handleRoleChange = async (memberId, newRole) => {
    try {
      await updateMemberRole(memberId, newRole);
      toast.success('Role updated');
    } catch {
      toast.error('Failed to update role');
    }
  };

  const roleColors = {
    owner: 'purple',
    admin: 'blue',
    member: 'gray',
    viewer: 'green',
  };

  return (
    <div className="card">
      <div className="flex items-center justify-between p-6 border-b border-gray-200">
        <div>
          <h3 className="text-lg font-semibold text-gray-900">Team Members</h3>
          <p className="text-sm text-gray-500">{members.length} member(s)</p>
        </div>
        {isAdmin && (
          <Button onClick={() => setShowAddModal(true)} icon={UserPlus} size="sm">
            Add Member
          </Button>
        )}
      </div>

      <div className="divide-y divide-gray-200">
        {members.map((member) => (
          <div key={member.id} className="flex items-center justify-between p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
                <span className="text-sm font-semibold text-primary-700">
                  {member.full_name?.charAt(0)?.toUpperCase() || '?'}
                </span>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-900">{member.full_name}</p>
                <p className="text-xs text-gray-500">{member.email}</p>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <Badge color={roleColors[member.role]}>{member.role}</Badge>
              <span className="text-xs text-gray-400">
                {member.joined_at && format(new Date(member.joined_at), 'MMM d, yyyy')}
              </span>

              {isAdmin && member.user_id !== user?.id && (
                <div className="flex items-center gap-1">
                  <select
                    value={member.role}
                    onChange={(e) => handleRoleChange(member.id, e.target.value)}
                    className="text-xs border border-gray-200 rounded px-1.5 py-1"
                  >
                    <option value="member">Member</option>
                    <option value="admin">Admin</option>
                    <option value="viewer">Viewer</option>
                  </select>
                  <button
                    onClick={() => handleRemove(member.id, member.full_name)}
                    className="p-1 text-gray-400 hover:text-red-500"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      <Modal isOpen={showAddModal} onClose={() => setShowAddModal(false)} title="Add Team Member">
        <form onSubmit={handleAdd} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="input-field"
              placeholder="colleague@company.com"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Role</label>
            <select
              value={role}
              onChange={(e) => setRole(e.target.value)}
              className="input-field"
            >
              <option value="member">Member</option>
              <option value="admin">Admin</option>
              <option value="viewer">Viewer</option>
            </select>
          </div>
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setShowAddModal(false)}>Cancel</Button>
            <Button type="submit" loading={loading}>Add Member</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
