import { useNavigate } from 'react-router-dom';
import { RiskBadge, StatusBadge } from '../Common/Badge';
import { FileText, Calendar, BarChart3, Trash2 } from 'lucide-react';
import { useContractStore } from '../../stores/contractStore';
import { useAnalysisStore } from '../../stores/analysisStore';
import { format } from 'date-fns';
import toast from 'react-hot-toast';

export default function ContractCard({ contract, onClick }) {
  const navigate = useNavigate();
  const { deleteContract } = useContractStore();
  const { analyzeContract, analyzing } = useAnalysisStore();

  const handleAnalyze = async (e) => {
    e.stopPropagation();
    try {
      await analyzeContract(contract.id);
      toast.success('Analysis complete');
      navigate(`/analysis/${contract.id}`);
    } catch (err) {
      toast.error(err.message);
    }
  };

  const handleDelete = async (e) => {
    e.stopPropagation();
    if (window.confirm('Are you sure you want to delete this contract?')) {
      try {
        await deleteContract(contract.id);
        toast.success('Contract deleted');
      } catch (err) {
        toast.error('Failed to delete contract');
      }
    }
  };

  const handleView = () => {
    if (contract.status === 'analyzed') {
      navigate(`/analysis/${contract.id}`);
    } else {
      onClick?.(contract);
    }
  };

  return (
    <div
      onClick={handleView}
      className="card p-5 cursor-pointer hover:shadow-md transition-shadow group"
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2">
          <FileText className="w-5 h-5 text-primary-500" />
          <h3 className="font-semibold text-gray-900 text-sm line-clamp-1">
            {contract.title}
          </h3>
        </div>
        <StatusBadge status={contract.status} />
      </div>

      <p className="text-xs text-gray-500 mb-3 line-clamp-1">{contract.filename}</p>

      <div className="flex items-center gap-4 text-xs text-gray-500 mb-4">
        <span className="flex items-center gap-1">
          <Calendar className="w-3.5 h-3.5" />
          {format(new Date(contract.created_at), 'MMM d, yyyy')}
        </span>
        {contract.overall_risk_score !== null && contract.overall_risk_score !== undefined && (
          <span className="flex items-center gap-1">
            <BarChart3 className="w-3.5 h-3.5" />
            {contract.overall_risk_score}/10
          </span>
        )}
      </div>

      {contract.risk_level && (
        <div className="mb-3">
          <RiskBadge level={contract.risk_level} />
        </div>
      )}

      <div className="flex items-center gap-2 pt-3 border-t border-gray-100">
        {contract.status === 'uploaded' && (
          <button
            onClick={handleAnalyze}
            disabled={analyzing}
            className="text-xs text-primary-600 font-medium hover:text-primary-700"
          >
            {analyzing ? 'Analyzing...' : 'Analyze'}
          </button>
        )}
        {contract.status === 'analyzed' && (
          <button
            onClick={handleView}
            className="text-xs text-primary-600 font-medium hover:text-primary-700"
          >
            View Analysis
          </button>
        )}
        <div className="flex-1" />
        <button
          onClick={handleDelete}
          className="opacity-0 group-hover:opacity-100 p-1 text-gray-400 hover:text-red-500 transition-all"
        >
          <Trash2 className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
