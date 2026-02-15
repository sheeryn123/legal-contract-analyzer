import { useState, useEffect } from 'react';
import { useContractStore } from '../../stores/contractStore';
import Button from '../Common/Button';
import { GitCompare } from 'lucide-react';

export default function VersionSelector({ onCompare }) {
  const { contracts, fetchContracts } = useContractStore();
  const [contractA, setContractA] = useState('');
  const [contractB, setContractB] = useState('');

  useEffect(() => {
    fetchContracts({ page_size: 100, status: 'analyzed' });
  }, [fetchContracts]);

  const analyzedContracts = contracts.filter((c) => c.status === 'analyzed');

  const handleCompare = () => {
    if (contractA && contractB && contractA !== contractB) {
      onCompare(parseInt(contractA), parseInt(contractB));
    }
  };

  return (
    <div className="card p-6">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">Select Contracts to Compare</h3>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Contract A (Original)
          </label>
          <select
            value={contractA}
            onChange={(e) => setContractA(e.target.value)}
            className="input-field"
          >
            <option value="">Select a contract...</option>
            {analyzedContracts.map((c) => (
              <option key={c.id} value={c.id} disabled={c.id.toString() === contractB}>
                {c.title} (v{c.version})
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Contract B (Updated)
          </label>
          <select
            value={contractB}
            onChange={(e) => setContractB(e.target.value)}
            className="input-field"
          >
            <option value="">Select a contract...</option>
            {analyzedContracts.map((c) => (
              <option key={c.id} value={c.id} disabled={c.id.toString() === contractA}>
                {c.title} (v{c.version})
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="flex justify-end mt-6">
        <Button
          onClick={handleCompare}
          disabled={!contractA || !contractB || contractA === contractB}
          icon={GitCompare}
        >
          Compare Contracts
        </Button>
      </div>
    </div>
  );
}
