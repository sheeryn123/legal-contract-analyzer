import { useState } from 'react';
import { RiskBadge } from '../Common/Badge';
import Badge from '../Common/Badge';
import { ChevronDown, ChevronRight, Filter } from 'lucide-react';

export default function ClauseList({ clauses = [], onSelect }) {
  const [expandedId, setExpandedId] = useState(null);
  const [filterType, setFilterType] = useState('all');
  const [filterRisk, setFilterRisk] = useState('all');

  const clauseTypes = [...new Set(clauses.map((c) => c.clause_type))];

  const filtered = clauses.filter((c) => {
    if (filterType !== 'all' && c.clause_type !== filterType) return false;
    if (filterRisk !== 'all' && c.risk_level !== filterRisk) return false;
    return true;
  });

  return (
    <div>
      <div className="flex items-center gap-3 mb-4 flex-wrap">
        <Filter className="w-4 h-4 text-gray-400" />
        <select
          value={filterType}
          onChange={(e) => setFilterType(e.target.value)}
          className="text-xs border border-gray-300 rounded-lg px-2 py-1.5"
        >
          <option value="all">All Types</option>
          {clauseTypes.map((t) => (
            <option key={t} value={t}>
              {t.replace('_', ' ').replace(/\b\w/g, (c) => c.toUpperCase())}
            </option>
          ))}
        </select>
        <select
          value={filterRisk}
          onChange={(e) => setFilterRisk(e.target.value)}
          className="text-xs border border-gray-300 rounded-lg px-2 py-1.5"
        >
          <option value="all">All Risk Levels</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
        <span className="text-xs text-gray-500">{filtered.length} clauses</span>
      </div>

      <div className="space-y-2">
        {filtered.map((clause) => {
          const isExpanded = expandedId === clause.id;
          return (
            <div
              key={clause.id}
              className="border border-gray-200 rounded-lg overflow-hidden"
            >
              <button
                onClick={() => setExpandedId(isExpanded ? null : clause.id)}
                className="w-full flex items-center gap-3 p-3 text-left hover:bg-gray-50 transition-colors"
              >
                {isExpanded ? (
                  <ChevronDown className="w-4 h-4 text-gray-400 flex-shrink-0" />
                ) : (
                  <ChevronRight className="w-4 h-4 text-gray-400 flex-shrink-0" />
                )}
                <Badge color="blue">
                  {clause.clause_type.replace('_', ' ')}
                </Badge>
                <span className="text-sm text-gray-700 flex-1 truncate">
                  {clause.title || clause.text.substring(0, 80)}
                </span>
                <div className="flex items-center gap-2 flex-shrink-0">
                  {clause.risk_score !== null && (
                    <span className="text-xs text-gray-500">{clause.risk_score}/10</span>
                  )}
                  <RiskBadge level={clause.risk_level} />
                </div>
              </button>

              {isExpanded && (
                <div className="px-4 pb-4 pt-0 border-t border-gray-100">
                  <p className="text-sm text-gray-700 whitespace-pre-wrap mt-3 mb-3">
                    {clause.text}
                  </p>
                  {clause.risk_factors && clause.risk_factors.length > 0 && (
                    <div className="bg-gray-50 rounded-lg p-3 mt-2">
                      <h5 className="text-xs font-semibold text-gray-600 mb-2">Risk Factors</h5>
                      {clause.risk_factors.map((f, i) => (
                        <div key={i} className="text-xs text-gray-600 mb-1">
                          <span className="font-medium">{f.name}</span>
                          {f.explanation && ` - ${f.explanation}`}
                        </div>
                      ))}
                    </div>
                  )}
                  <button
                    onClick={() => onSelect?.(clause)}
                    className="text-xs text-primary-600 font-medium mt-3 hover:text-primary-700"
                  >
                    View in context
                  </button>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
