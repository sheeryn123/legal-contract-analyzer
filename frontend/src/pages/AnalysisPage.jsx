import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useContractStore } from '../stores/contractStore';
import { useAnalysisStore } from '../stores/analysisStore';
import ContractViewer from '../components/Contract/ContractViewer';
import RiskDashboard from '../components/Analysis/RiskDashboard';
import ClauseList from '../components/Analysis/ClauseList';
import EntityPanel from '../components/Analysis/EntityPanel';
import Loading from '../components/Common/Loading';
import Button from '../components/Common/Button';
import { ArrowLeft, BarChart3, FileText, List, Tag, Download } from 'lucide-react';
import toast from 'react-hot-toast';

export default function AnalysisPage() {
  const { contractId } = useParams();
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState('risk');

  const {
    currentContract, clauses, entities, loading,
    fetchContract, fetchClauses, fetchEntities, clearCurrent,
  } = useContractStore();

  const { analyzeContract, analyzing, generateReport, generatingReport } = useAnalysisStore();

  useEffect(() => {
    if (contractId) {
      fetchContract(contractId);
      fetchClauses(contractId);
      fetchEntities(contractId);
    }
    return () => clearCurrent();
  }, [contractId]);

  const handleAnalyze = async () => {
    try {
      await analyzeContract(contractId);
      toast.success('Analysis complete');
      fetchContract(contractId);
      fetchClauses(contractId);
      fetchEntities(contractId);
    } catch (err) {
      toast.error(err.message);
    }
  };

  const handleExport = async () => {
    try {
      const result = await generateReport(contractId);
      toast.success('Report generated');
    } catch (err) {
      toast.error(err.message);
    }
  };

  if (loading && !currentContract) {
    return <Loading text="Loading contract..." fullPage />;
  }

  if (!currentContract) {
    return (
      <div className="text-center py-16">
        <h2 className="text-xl font-semibold text-gray-900">Contract not found</h2>
        <Button onClick={() => navigate('/contracts')} variant="secondary" className="mt-4">
          Back to Contracts
        </Button>
      </div>
    );
  }

  const tabs = [
    { key: 'risk', label: 'Risk Analysis', icon: BarChart3 },
    { key: 'document', label: 'Document', icon: FileText },
    { key: 'clauses', label: 'Clauses', icon: List },
    { key: 'entities', label: 'Entities', icon: Tag },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/contracts')} className="text-gray-400 hover:text-gray-600">
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{currentContract.title}</h1>
            <p className="text-sm text-gray-500">
              {currentContract.filename} | Version {currentContract.version}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {currentContract.status === 'uploaded' && (
            <Button onClick={handleAnalyze} loading={analyzing}>
              Analyze Contract
            </Button>
          )}
          {currentContract.status === 'analyzed' && (
            <Button onClick={handleExport} loading={generatingReport} icon={Download} variant="secondary">
              Export Report
            </Button>
          )}
        </div>
      </div>

      <div className="flex gap-1 bg-gray-100 p-1 rounded-xl w-fit">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              activeTab === tab.key
                ? 'bg-white text-gray-900 shadow-sm'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            <tab.icon className="w-4 h-4" />
            {tab.label}
          </button>
        ))}
      </div>

      {activeTab === 'risk' && (
        <RiskDashboard contract={currentContract} clauses={clauses} />
      )}
      {activeTab === 'document' && (
        <ContractViewer contract={currentContract} clauses={clauses} entities={entities} />
      )}
      {activeTab === 'clauses' && (
        <div className="card p-6">
          <ClauseList clauses={clauses} />
        </div>
      )}
      {activeTab === 'entities' && (
        <div className="card p-6">
          <EntityPanel entities={entities} />
        </div>
      )}
    </div>
  );
}
