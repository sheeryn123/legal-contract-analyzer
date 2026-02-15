import { useState, useEffect } from 'react';
import Button from '../components/Common/Button';
import Modal from '../components/Common/Modal';
import Badge from '../components/Common/Badge';
import Loading from '../components/Common/Loading';
import { RiskBadge } from '../components/Common/Badge';
import { Plus, Edit2, Trash2, Shield } from 'lucide-react';
import { contractsApi } from '../api/contracts';
import toast from 'react-hot-toast';
import client from '../api/client';

export default function RiskRulesPage() {
  const [rules, setRules] = useState([]);
  const [clauseTypes, setClauseTypes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [editingRule, setEditingRule] = useState(null);
  const [form, setForm] = useState({
    name: '', description: '', clause_type: '', pattern: '',
    keywords: '', risk_weight: 1.0, severity: 'medium', is_active: true,
  });

  useEffect(() => {
    fetchRules();
    fetchClauseTypes();
  }, []);

  const fetchRules = async () => {
    try {
      const { data } = await client.get('/risk-rules/');
      setRules(data);
    } catch (err) {
      toast.error('Failed to fetch rules');
    } finally {
      setLoading(false);
    }
  };

  const fetchClauseTypes = async () => {
    try {
      const { data } = await client.get('/risk-rules/clause-types');
      setClauseTypes(data);
    } catch (err) {
      console.error('Failed to fetch clause types');
    }
  };

  const resetForm = () => {
    setForm({
      name: '', description: '', clause_type: '', pattern: '',
      keywords: '', risk_weight: 1.0, severity: 'medium', is_active: true,
    });
    setEditingRule(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const payload = {
      ...form,
      keywords: form.keywords ? form.keywords.split(',').map((k) => k.trim()).filter(Boolean) : null,
      clause_type: form.clause_type || null,
      pattern: form.pattern || null,
    };

    try {
      if (editingRule) {
        await client.put(`/risk-rules/${editingRule.id}`, payload);
        toast.success('Rule updated');
      } else {
        await client.post('/risk-rules/', payload);
        toast.success('Rule created');
      }
      fetchRules();
      setShowCreate(false);
      resetForm();
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to save rule');
    }
  };

  const handleEdit = (rule) => {
    setForm({
      name: rule.name,
      description: rule.description || '',
      clause_type: rule.clause_type || '',
      pattern: rule.pattern || '',
      keywords: (rule.keywords || []).join(', '),
      risk_weight: rule.risk_weight,
      severity: rule.severity,
      is_active: rule.is_active,
    });
    setEditingRule(rule);
    setShowCreate(true);
  };

  const handleDelete = async (ruleId) => {
    if (!window.confirm('Delete this risk rule?')) return;
    try {
      await client.delete(`/risk-rules/${ruleId}`);
      toast.success('Rule deleted');
      fetchRules();
    } catch {
      toast.error('Failed to delete rule');
    }
  };

  if (loading) return <Loading text="Loading risk rules..." fullPage />;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Risk Rules</h1>
          <p className="text-gray-500 text-sm mt-1">Configure custom risk detection rules</p>
        </div>
        <Button onClick={() => { resetForm(); setShowCreate(true); }} icon={Plus}>
          Create Rule
        </Button>
      </div>

      <div className="space-y-3">
        {rules.length === 0 ? (
          <div className="card p-8 text-center">
            <Shield className="w-12 h-12 text-gray-300 mx-auto mb-4" />
            <h3 className="font-medium text-gray-900 mb-2">No custom rules</h3>
            <p className="text-sm text-gray-500">Create rules to customize risk analysis</p>
          </div>
        ) : (
          rules.map((rule) => (
            <div key={rule.id} className="card p-5">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="font-semibold text-gray-900">{rule.name}</h3>
                    <RiskBadge level={rule.severity} />
                    {!rule.is_active && <Badge color="gray">Inactive</Badge>}
                  </div>
                  {rule.description && (
                    <p className="text-sm text-gray-500 mb-2">{rule.description}</p>
                  )}
                  <div className="flex items-center gap-4 text-xs text-gray-400">
                    {rule.clause_type && (
                      <span>Type: <Badge color="blue">{rule.clause_type}</Badge></span>
                    )}
                    <span>Weight: {rule.risk_weight}</span>
                    {rule.keywords && rule.keywords.length > 0 && (
                      <span>Keywords: {rule.keywords.slice(0, 3).join(', ')}</span>
                    )}
                  </div>
                </div>
                <div className="flex items-center gap-1">
                  <button onClick={() => handleEdit(rule)} className="p-2 text-gray-400 hover:text-primary-600">
                    <Edit2 className="w-4 h-4" />
                  </button>
                  <button onClick={() => handleDelete(rule.id)} className="p-2 text-gray-400 hover:text-red-500">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      <Modal
        isOpen={showCreate}
        onClose={() => { setShowCreate(false); resetForm(); }}
        title={editingRule ? 'Edit Risk Rule' : 'Create Risk Rule'}
        size="lg"
      >
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Name</label>
            <input type="text" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="input-field" required />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
            <textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })}
              className="input-field" rows={2} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Clause Type</label>
              <select value={form.clause_type} onChange={(e) => setForm({ ...form, clause_type: e.target.value })}
                className="input-field">
                <option value="">Any type</option>
                {clauseTypes.map((ct) => (
                  <option key={ct.type} value={ct.type}>{ct.type.replace('_', ' ')}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Severity</label>
              <select value={form.severity} onChange={(e) => setForm({ ...form, severity: e.target.value })}
                className="input-field">
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="critical">Critical</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Regex Pattern</label>
            <input type="text" value={form.pattern} onChange={(e) => setForm({ ...form, pattern: e.target.value })}
              className="input-field font-mono text-sm" placeholder="e.g., auto.*renew" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Keywords (comma-separated)</label>
            <input type="text" value={form.keywords} onChange={(e) => setForm({ ...form, keywords: e.target.value })}
              className="input-field" placeholder="e.g., auto-renewal, automatic renewal" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Risk Weight ({form.risk_weight})
            </label>
            <input type="range" min="0" max="10" step="0.5" value={form.risk_weight}
              onChange={(e) => setForm({ ...form, risk_weight: parseFloat(e.target.value) })}
              className="w-full" />
          </div>
          <div className="flex items-center gap-2">
            <input type="checkbox" checked={form.is_active}
              onChange={(e) => setForm({ ...form, is_active: e.target.checked })}
              className="rounded border-gray-300" />
            <label className="text-sm text-gray-700">Active</label>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => { setShowCreate(false); resetForm(); }}>Cancel</Button>
            <Button type="submit">{editingRule ? 'Update' : 'Create'} Rule</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
