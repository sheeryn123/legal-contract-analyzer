import { useState, useMemo } from 'react';
import { RiskBadge } from '../Common/Badge';
import Badge from '../Common/Badge';

export default function ContractViewer({ contract, clauses = [], entities = [] }) {
  const [highlightType, setHighlightType] = useState('clauses');
  const [selectedClause, setSelectedClause] = useState(null);

  const clauseColors = {
    termination: 'bg-red-100 border-red-300',
    liability: 'bg-orange-100 border-orange-300',
    indemnification: 'bg-amber-100 border-amber-300',
    confidentiality: 'bg-blue-100 border-blue-300',
    intellectual_property: 'bg-purple-100 border-purple-300',
    payment: 'bg-green-100 border-green-300',
    warranty: 'bg-yellow-100 border-yellow-300',
    non_compete: 'bg-pink-100 border-pink-300',
    force_majeure: 'bg-cyan-100 border-cyan-300',
    dispute_resolution: 'bg-indigo-100 border-indigo-300',
    assignment: 'bg-teal-100 border-teal-300',
    insurance: 'bg-lime-100 border-lime-300',
    general: 'bg-gray-100 border-gray-300',
  };

  const entityColors = {
    ORGANIZATION: 'bg-blue-200',
    PERSON: 'bg-green-200',
    DATE: 'bg-yellow-200',
    MONETARY_AMOUNT: 'bg-emerald-200',
    DURATION: 'bg-purple-200',
    PERCENTAGE: 'bg-orange-200',
    OBLIGATION: 'bg-red-200',
    PROHIBITION: 'bg-pink-200',
    GOVERNING_LAW: 'bg-indigo-200',
    LOCATION: 'bg-teal-200',
  };

  const rawText = contract?.raw_text || '';

  const renderedText = useMemo(() => {
    if (!rawText) return null;

    if (highlightType === 'clauses' && clauses.length > 0) {
      return (
        <div className="space-y-4">
          {clauses.map((clause, idx) => (
            <div
              key={clause.id || idx}
              onClick={() => setSelectedClause(clause)}
              className={`p-4 rounded-lg border-l-4 cursor-pointer transition-colors ${
                clauseColors[clause.clause_type] || clauseColors.general
              } ${selectedClause?.id === clause.id ? 'ring-2 ring-primary-500' : ''}`}
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  {clause.section_number && (
                    <Badge color="gray">{clause.section_number}</Badge>
                  )}
                  <span className="text-xs font-semibold text-gray-700 uppercase">
                    {clause.clause_type.replace('_', ' ')}
                  </span>
                </div>
                <RiskBadge level={clause.risk_level} />
              </div>
              {clause.title && (
                <h4 className="text-sm font-medium text-gray-900 mb-1">{clause.title}</h4>
              )}
              <p className="text-sm text-gray-700 whitespace-pre-wrap">
                {clause.text.length > 500 ? clause.text.substring(0, 500) + '...' : clause.text}
              </p>
            </div>
          ))}
        </div>
      );
    }

    return (
      <div className="whitespace-pre-wrap text-sm text-gray-800 leading-relaxed font-mono">
        {rawText}
      </div>
    );
  }, [rawText, highlightType, clauses, selectedClause]);

  return (
    <div className="flex gap-6">
      <div className="flex-1">
        <div className="flex items-center gap-2 mb-4">
          <button
            onClick={() => setHighlightType('clauses')}
            className={`px-3 py-1.5 text-xs rounded-lg font-medium transition-colors ${
              highlightType === 'clauses'
                ? 'bg-primary-100 text-primary-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            Clauses ({clauses.length})
          </button>
          <button
            onClick={() => setHighlightType('entities')}
            className={`px-3 py-1.5 text-xs rounded-lg font-medium transition-colors ${
              highlightType === 'entities'
                ? 'bg-primary-100 text-primary-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            Entities ({entities.length})
          </button>
          <button
            onClick={() => setHighlightType('raw')}
            className={`px-3 py-1.5 text-xs rounded-lg font-medium transition-colors ${
              highlightType === 'raw'
                ? 'bg-primary-100 text-primary-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            Raw Text
          </button>
        </div>

        <div className="card p-6 max-h-[70vh] overflow-y-auto">
          {renderedText}
        </div>
      </div>

      {selectedClause && (
        <div className="w-80 card p-5 h-fit sticky top-6">
          <h3 className="font-semibold text-gray-900 mb-3">Clause Details</h3>
          <div className="space-y-3 text-sm">
            <div>
              <span className="text-gray-500">Type:</span>{' '}
              <span className="font-medium capitalize">{selectedClause.clause_type.replace('_', ' ')}</span>
            </div>
            {selectedClause.title && (
              <div>
                <span className="text-gray-500">Title:</span>{' '}
                <span className="font-medium">{selectedClause.title}</span>
              </div>
            )}
            <div>
              <span className="text-gray-500">Risk:</span>{' '}
              <RiskBadge level={selectedClause.risk_level} />
              {selectedClause.risk_score !== null && (
                <span className="ml-2 text-gray-600">({selectedClause.risk_score}/10)</span>
              )}
            </div>
            {selectedClause.risk_factors && selectedClause.risk_factors.length > 0 && (
              <div>
                <span className="text-gray-500 block mb-1">Risk Factors:</span>
                <ul className="space-y-1">
                  {selectedClause.risk_factors.map((f, i) => (
                    <li key={i} className="text-xs bg-gray-50 p-2 rounded">
                      <span className="font-medium">{f.name}</span>
                      {f.explanation && <p className="text-gray-500 mt-0.5">{f.explanation}</p>}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
          <button
            onClick={() => setSelectedClause(null)}
            className="mt-4 text-xs text-gray-500 hover:text-gray-700"
          >
            Close
          </button>
        </div>
      )}
    </div>
  );
}
