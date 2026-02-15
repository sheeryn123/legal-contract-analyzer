import { useState } from 'react';
import { useAnalysisStore } from '../stores/analysisStore';
import VersionSelector from '../components/Comparison/VersionSelector';
import DiffViewer from '../components/Comparison/DiffViewer';
import ChangeImpact from '../components/Comparison/ChangeImpact';
import Loading from '../components/Common/Loading';
import toast from 'react-hot-toast';

export default function ComparisonPage() {
  const { comparisonResult, comparing, compareContracts } = useAnalysisStore();
  const [activeView, setActiveView] = useState('impact');

  const handleCompare = async (idA, idB) => {
    try {
      await compareContracts(idA, idB);
      toast.success('Comparison complete');
    } catch (err) {
      toast.error(err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Contract Comparison</h1>
        <p className="text-gray-500 text-sm mt-1">Compare two contract versions side by side</p>
      </div>

      <VersionSelector onCompare={handleCompare} />

      {comparing && <Loading text="Comparing contracts..." />}

      {comparisonResult && (
        <>
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-900">
              {comparisonResult.contract_a_title} vs {comparisonResult.contract_b_title}
            </h2>
            <div className="flex gap-1 bg-gray-100 p-1 rounded-lg">
              <button
                onClick={() => setActiveView('impact')}
                className={`px-3 py-1.5 text-xs rounded font-medium ${
                  activeView === 'impact' ? 'bg-white shadow-sm text-gray-900' : 'text-gray-500'
                }`}
              >
                Impact Analysis
              </button>
              <button
                onClick={() => setActiveView('diff')}
                className={`px-3 py-1.5 text-xs rounded font-medium ${
                  activeView === 'diff' ? 'bg-white shadow-sm text-gray-900' : 'text-gray-500'
                }`}
              >
                Detailed Diff
              </button>
            </div>
          </div>

          {activeView === 'impact' && <ChangeImpact comparisonResult={comparisonResult} />}
          {activeView === 'diff' && <DiffViewer comparisonResult={comparisonResult} />}
        </>
      )}
    </div>
  );
}
