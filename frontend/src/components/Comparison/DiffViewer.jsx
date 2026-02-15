import { useState } from 'react';
import { RiskBadge } from '../Common/Badge';
import Badge from '../Common/Badge';

export default function DiffViewer({ comparisonResult }) {
  const [viewMode, setViewMode] = useState('clauses');

  if (!comparisonResult) return null;

  const { clause_diffs = [], word_level_diffs = [] } = comparisonResult;

  return (
    <div>
      <div className="flex items-center gap-2 mb-4">
        <button
          onClick={() => setViewMode('clauses')}
          className={`px-3 py-1.5 text-xs rounded-lg font-medium transition-colors ${
            viewMode === 'clauses' ? 'bg-primary-100 text-primary-700' : 'bg-gray-100 text-gray-600'
          }`}
        >
          Clause Differences
        </button>
        <button
          onClick={() => setViewMode('words')}
          className={`px-3 py-1.5 text-xs rounded-lg font-medium transition-colors ${
            viewMode === 'words' ? 'bg-primary-100 text-primary-700' : 'bg-gray-100 text-gray-600'
          }`}
        >
          Word-Level Diff
        </button>
      </div>

      {viewMode === 'clauses' ? (
        <div className="space-y-4">
          {clause_diffs.map((diff, idx) => (
            <div key={idx} className={`card p-4 border-l-4 ${
              diff.status === 'added' ? 'border-green-500' :
              diff.status === 'removed' ? 'border-red-500' :
              diff.status === 'modified' ? 'border-yellow-500' : 'border-gray-300'
            }`}>
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <Badge color={
                    diff.status === 'added' ? 'green' :
                    diff.status === 'removed' ? 'red' :
                    diff.status === 'modified' ? 'yellow' : 'gray'
                  }>
                    {diff.status.toUpperCase()}
                  </Badge>
                  <span className="text-sm font-medium text-gray-700 capitalize">
                    {diff.clause_type.replace('_', ' ')}
                  </span>
                </div>
                {diff.similarity_score !== undefined && diff.similarity_score !== null && (
                  <span className="text-xs text-gray-500">
                    {(diff.similarity_score * 100).toFixed(0)}% similar
                  </span>
                )}
              </div>

              {diff.status === 'modified' && (
                <div className="grid grid-cols-2 gap-4">
                  <div className="bg-red-50 rounded-lg p-3">
                    <h5 className="text-xs font-semibold text-red-700 mb-2">Original</h5>
                    <p className="text-xs text-gray-700 whitespace-pre-wrap">
                      {diff.old_clause?.text?.substring(0, 300) || 'N/A'}
                      {diff.old_clause?.text?.length > 300 ? '...' : ''}
                    </p>
                    {diff.old_clause?.risk_level && (
                      <div className="mt-2"><RiskBadge level={diff.old_clause.risk_level} /></div>
                    )}
                  </div>
                  <div className="bg-green-50 rounded-lg p-3">
                    <h5 className="text-xs font-semibold text-green-700 mb-2">Updated</h5>
                    <p className="text-xs text-gray-700 whitespace-pre-wrap">
                      {diff.new_clause?.text?.substring(0, 300) || 'N/A'}
                      {diff.new_clause?.text?.length > 300 ? '...' : ''}
                    </p>
                    {diff.new_clause?.risk_level && (
                      <div className="mt-2"><RiskBadge level={diff.new_clause.risk_level} /></div>
                    )}
                  </div>
                </div>
              )}

              {diff.status === 'added' && diff.new_clause && (
                <div className="bg-green-50 rounded-lg p-3">
                  <p className="text-xs text-gray-700 whitespace-pre-wrap">
                    {diff.new_clause.text?.substring(0, 400)}
                  </p>
                </div>
              )}

              {diff.status === 'removed' && diff.old_clause && (
                <div className="bg-red-50 rounded-lg p-3">
                  <p className="text-xs text-gray-700 whitespace-pre-wrap line-through">
                    {diff.old_clause.text?.substring(0, 400)}
                  </p>
                </div>
              )}

              {diff.impact_level && (
                <div className="mt-2 text-xs text-gray-500">
                  Impact: <RiskBadge level={diff.impact_level} />
                  {diff.impact_score && ` (${diff.impact_score}/10)`}
                </div>
              )}
            </div>
          ))}
        </div>
      ) : (
        <div className="card p-6 max-h-[60vh] overflow-y-auto">
          <div className="text-sm leading-relaxed">
            {word_level_diffs.slice(0, 200).map((diff, idx) => {
              if (diff.type === 'unchanged') {
                return <span key={idx} className="text-gray-700">{diff.old_text} </span>;
              }
              if (diff.type === 'added') {
                return <span key={idx} className="bg-green-200 text-green-900 px-0.5">{diff.new_text} </span>;
              }
              if (diff.type === 'removed') {
                return <span key={idx} className="bg-red-200 text-red-900 line-through px-0.5">{diff.old_text} </span>;
              }
              if (diff.type === 'modified') {
                return (
                  <span key={idx}>
                    <span className="bg-red-200 text-red-900 line-through px-0.5">{diff.old_text}</span>
                    <span className="bg-green-200 text-green-900 px-0.5">{diff.new_text}</span>{' '}
                  </span>
                );
              }
              return null;
            })}
          </div>
        </div>
      )}
    </div>
  );
}
