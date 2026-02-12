import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { useContractStore } from '../../stores/contractStore';
import Button from '../Common/Button';
import { Upload, FileText, X } from 'lucide-react';
import toast from 'react-hot-toast';

export default function ContractUpload({ onUploadComplete }) {
  const [file, setFile] = useState(null);
  const [title, setTitle] = useState('');
  const { uploadContract, loading } = useContractStore();

  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      const f = acceptedFiles[0];
      setFile(f);
      if (!title) {
        setTitle(f.name.replace(/\.[^/.]+$/, ''));
      }
    }
  }, [title]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
    },
    maxFiles: 1,
    maxSize: 50 * 1024 * 1024,
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      toast.error('Please select a file');
      return;
    }
    try {
      const contract = await uploadContract(file, title || file.name);
      toast.success('Contract uploaded successfully');
      setFile(null);
      setTitle('');
      onUploadComplete?.(contract);
    } catch (err) {
      toast.error(err.message || 'Upload failed');
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Contract Title</label>
        <input
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className="input-field"
          placeholder="e.g., Service Agreement - Acme Corp"
        />
      </div>

      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
          isDragActive
            ? 'border-primary-400 bg-primary-50'
            : file
              ? 'border-green-400 bg-green-50'
              : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
        }`}
      >
        <input {...getInputProps()} />
        {file ? (
          <div className="flex items-center justify-center gap-3">
            <FileText className="w-8 h-8 text-green-600" />
            <div className="text-left">
              <p className="text-sm font-medium text-gray-900">{file.name}</p>
              <p className="text-xs text-gray-500">
                {(file.size / 1024 / 1024).toFixed(2)} MB
              </p>
            </div>
            <button
              type="button"
              onClick={(e) => { e.stopPropagation(); setFile(null); }}
              className="p-1 hover:bg-gray-100 rounded"
            >
              <X className="w-4 h-4 text-gray-400" />
            </button>
          </div>
        ) : (
          <>
            <Upload className="w-10 h-10 text-gray-400 mx-auto mb-3" />
            <p className="text-sm text-gray-600">
              {isDragActive
                ? 'Drop your contract here'
                : 'Drag & drop a contract, or click to browse'}
            </p>
            <p className="text-xs text-gray-400 mt-1">
              Supports PDF, DOCX, TXT (max 50MB)
            </p>
          </>
        )}
      </div>

      <div className="flex justify-end">
        <Button type="submit" loading={loading} disabled={!file} icon={Upload}>
          Upload Contract
        </Button>
      </div>
    </form>
  );
}
