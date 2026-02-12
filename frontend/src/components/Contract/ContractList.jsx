import { useEffect } from 'react';
import { useContractStore } from '../../stores/contractStore';
import ContractCard from './ContractCard';
import Loading from '../Common/Loading';
import { FileText } from 'lucide-react';

export default function ContractList({ onSelectContract }) {
  const { contracts, pagination, loading, fetchContracts } = useContractStore();

  useEffect(() => {
    fetchContracts();
  }, [fetchContracts]);

  if (loading && contracts.length === 0) {
    return <Loading text="Loading contracts..." />;
  }

  if (contracts.length === 0) {
    return (
      <div className="text-center py-16">
        <FileText className="w-16 h-16 text-gray-300 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">No contracts yet</h3>
        <p className="text-gray-500">Upload your first contract to get started</p>
      </div>
    );
  }

  const handlePageChange = (page) => {
    fetchContracts({ page });
  };

  return (
    <div>
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {contracts.map((contract) => (
          <ContractCard
            key={contract.id}
            contract={contract}
            onClick={() => onSelectContract?.(contract)}
          />
        ))}
      </div>

      {pagination.pages > 1 && (
        <div className="flex items-center justify-center gap-2 mt-8">
          <button
            onClick={() => handlePageChange(pagination.page - 1)}
            disabled={pagination.page <= 1}
            className="btn-secondary text-sm disabled:opacity-50"
          >
            Previous
          </button>
          <span className="text-sm text-gray-600">
            Page {pagination.page} of {pagination.pages}
          </span>
          <button
            onClick={() => handlePageChange(pagination.page + 1)}
            disabled={pagination.page >= pagination.pages}
            className="btn-secondary text-sm disabled:opacity-50"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}
