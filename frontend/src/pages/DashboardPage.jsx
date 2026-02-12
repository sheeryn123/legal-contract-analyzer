import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useContractStore } from '../stores/contractStore';
import { RiskBadge, StatusBadge } from '../components/Common/Badge';
import Loading from '../components/Common/Loading';
import { FileText, BarChart3, AlertTriangle, Clock, Upload, ArrowRight } from 'lucide-react';
import { format } from 'date-fns';

export default function DashboardPage() {
  const navigate = useNavigate();
  const { dashboard, loading, fetchDashboard } = useContractStore();

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

  if (loading && !dashboard) return <Loading text="Loading dashboard..." fullPage />;

  const stats = dashboard || {
    total_contracts: 0,
    analyzed_contracts: 0,
    pending_contracts: 0,
    average_risk_score: 0,
    risk_distribution: {},
    recent_contracts: [],
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-500 text-sm mt-1">Overview of your contract analysis</p>
        </div>
        <button
          onClick={() => navigate('/contracts')}
          className="btn-primary flex items-center gap-2"
        >
          <Upload className="w-4 h-4" /> Upload Contract
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="card p-5">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-blue-100 rounded-xl">
              <FileText className="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">{stats.total_contracts}</p>
              <p className="text-xs text-gray-500">Total Contracts</p>
            </div>
          </div>
        </div>

        <div className="card p-5">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-green-100 rounded-xl">
              <BarChart3 className="w-5 h-5 text-green-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">{stats.analyzed_contracts}</p>
              <p className="text-xs text-gray-500">Analyzed</p>
            </div>
          </div>
        </div>

        <div className="card p-5">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-yellow-100 rounded-xl">
              <Clock className="w-5 h-5 text-yellow-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">{stats.pending_contracts}</p>
              <p className="text-xs text-gray-500">Pending</p>
            </div>
          </div>
        </div>

        <div className="card p-5">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-red-100 rounded-xl">
              <AlertTriangle className="w-5 h-5 text-red-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">
                {stats.average_risk_score || '0.0'}
              </p>
              <p className="text-xs text-gray-500">Avg Risk Score</p>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 card">
          <div className="p-5 border-b border-gray-200">
            <h2 className="font-semibold text-gray-900">Recent Contracts</h2>
          </div>
          <div className="divide-y divide-gray-100">
            {(stats.recent_contracts || []).length === 0 ? (
              <div className="p-8 text-center text-gray-500">
                <FileText className="w-10 h-10 text-gray-300 mx-auto mb-3" />
                <p className="text-sm">No contracts yet. Upload one to get started.</p>
              </div>
            ) : (
              stats.recent_contracts.map((contract) => (
                <div
                  key={contract.id}
                  onClick={() =>
                    navigate(
                      contract.status === 'analyzed'
                        ? `/analysis/${contract.id}`
                        : '/contracts'
                    )
                  }
                  className="flex items-center justify-between p-4 hover:bg-gray-50 cursor-pointer"
                >
                  <div className="flex items-center gap-3">
                    <FileText className="w-5 h-5 text-gray-400" />
                    <div>
                      <p className="text-sm font-medium text-gray-900">{contract.title}</p>
                      <p className="text-xs text-gray-500">
                        {format(new Date(contract.created_at), 'MMM d, yyyy')}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    {contract.risk_level && <RiskBadge level={contract.risk_level} />}
                    <StatusBadge status={contract.status} />
                    <ArrowRight className="w-4 h-4 text-gray-400" />
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="card p-5">
          <h2 className="font-semibold text-gray-900 mb-4">Risk Distribution</h2>
          {Object.keys(stats.risk_distribution || {}).length === 0 ? (
            <div className="text-center text-gray-500 py-8">
              <BarChart3 className="w-10 h-10 text-gray-300 mx-auto mb-3" />
              <p className="text-sm">No risk data available</p>
            </div>
          ) : (
            <div className="space-y-3">
              {Object.entries(stats.risk_distribution).map(([level, count]) => (
                <div key={level} className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <RiskBadge level={level} />
                  </div>
                  <span className="text-sm font-semibold text-gray-700">{count}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
