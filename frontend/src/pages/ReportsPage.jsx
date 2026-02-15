import { useState, useEffect } from 'react';
import { useContractStore } from '../stores/contractStore';
import { useAnalysisStore } from '../stores/analysisStore';
import Button from '../components/Common/Button';
import Loading from '../components/Common/Loading';
import { RiskBadge } from '../components/Common/Badge';
import { FileOutput, Download, FileText } from 'lucide-react';
import { format } from 'date-fns';
import toast from 'react-hot-toast';

export default function ReportsPage() {
  const { contracts, loading: contractsLoading, fetchContracts } = useContractStore();
  const { generateReport, downloadReport, generatingReport } = useAnalysisStore();
  const [selectedContract, setSelectedContract] = useState('');
  const [options, setOptions] = useState({
    includeClauses: true,
    includeEntities: true,
    includeRiskAnalysis: true,
    includeRecommendations: true,
  });
  const [generatedReports, setGeneratedReports] = useState([]);

  useEffect(() => {
    fetchContracts({ status: 'analyzed', page_size: 100 });
  }, [fetchContracts]);

  const analyzedContracts = contracts.filter((c) => c.status === 'analyzed');

  const handleGenerate = async () => {
    if (!selectedContract) {
      toast.error('Select a contract first');
      return;
    }
    try {
      const result = await generateReport(parseInt(selectedContract), options);
      toast.success('Report generated successfully');
      setGeneratedReports((prev) => [result, ...prev]);
    } catch (err) {
      toast.error(err.message);
    }
  };

  const handleDownload = async (report) => {
    if (report.download_url) {
      const filename = report.download_url.split('/').pop();
      await downloadReport(filename);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Reports</h1>
        <p className="text-gray-500 text-sm mt-1">Generate and download analysis reports</p>
      </div>

      <div className="card p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Generate New Report</h2>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Select Contract</label>
            <select
              value={selectedContract}
              onChange={(e) => setSelectedContract(e.target.value)}
              className="input-field"
            >
              <option value="">Choose an analyzed contract...</option>
              {analyzedContracts.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.title} - Risk: {c.risk_level || 'N/A'} ({c.overall_risk_score || 0}/10)
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Include in Report</label>
            <div className="space-y-2">
              {[
                { key: 'includeClauses', label: 'Clause Analysis' },
                { key: 'includeEntities', label: 'Extracted Entities' },
                { key: 'includeRiskAnalysis', label: 'Risk Analysis' },
                { key: 'includeRecommendations', label: 'Recommendations' },
              ].map(({ key, label }) => (
                <label key={key} className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={options[key]}
                    onChange={(e) => setOptions({ ...options, [key]: e.target.checked })}
                    className="rounded border-gray-300 text-primary-600"
                  />
                  <span className="text-sm text-gray-700">{label}</span>
                </label>
              ))}
            </div>
          </div>

          <Button
            onClick={handleGenerate}
            loading={generatingReport}
            disabled={!selectedContract}
            icon={FileOutput}
          >
            Generate PDF Report
          </Button>
        </div>
      </div>

      {generatedReports.length > 0 && (
        <div className="card">
          <div className="p-5 border-b border-gray-200">
            <h2 className="font-semibold text-gray-900">Generated Reports</h2>
          </div>
          <div className="divide-y divide-gray-100">
            {generatedReports.map((report, idx) => (
              <div key={idx} className="flex items-center justify-between p-4">
                <div className="flex items-center gap-3">
                  <FileText className="w-5 h-5 text-red-500" />
                  <div>
                    <p className="text-sm font-medium text-gray-900">{report.contract_title}</p>
                    <p className="text-xs text-gray-500">
                      Generated {format(new Date(report.generated_at), 'MMM d, yyyy h:mm a')}
                    </p>
                  </div>
                </div>
                <Button
                  variant="secondary"
                  size="sm"
                  icon={Download}
                  onClick={() => handleDownload(report)}
                >
                  Download
                </Button>
              </div>
            ))}
          </div>
        </div>
      )}

      {analyzedContracts.length === 0 && !contractsLoading && (
        <div className="card p-8 text-center">
          <FileOutput className="w-12 h-12 text-gray-300 mx-auto mb-4" />
          <h3 className="font-medium text-gray-900 mb-2">No analyzed contracts</h3>
          <p className="text-sm text-gray-500">Analyze a contract first to generate reports</p>
        </div>
      )}
    </div>
  );
}
