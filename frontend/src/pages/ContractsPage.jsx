import { useState } from 'react';
import ContractList from '../components/Contract/ContractList';
import ContractUpload from '../components/Contract/ContractUpload';
import Modal from '../components/Common/Modal';
import Button from '../components/Common/Button';
import { useContractStore } from '../stores/contractStore';
import { Plus, Search } from 'lucide-react';

export default function ContractsPage() {
  const [showUpload, setShowUpload] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const { fetchContracts } = useContractStore();

  const handleSearch = (e) => {
    e.preventDefault();
    fetchContracts({ search: searchTerm || undefined });
  };

  const handleUploadComplete = () => {
    setShowUpload(false);
    fetchContracts();
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Contracts</h1>
          <p className="text-gray-500 text-sm mt-1">Manage and analyze your contracts</p>
        </div>
        <Button onClick={() => setShowUpload(true)} icon={Plus}>
          Upload Contract
        </Button>
      </div>

      <div className="card p-4">
        <form onSubmit={handleSearch} className="flex gap-3">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="input-field pl-10"
              placeholder="Search contracts..."
            />
          </div>
          <Button type="submit" variant="secondary">Search</Button>
        </form>
      </div>

      <ContractList />

      <Modal isOpen={showUpload} onClose={() => setShowUpload(false)} title="Upload Contract" size="lg">
        <ContractUpload onUploadComplete={handleUploadComplete} />
      </Modal>
    </div>
  );
}
