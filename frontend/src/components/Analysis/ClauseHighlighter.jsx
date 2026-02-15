import Badge from '../Common/Badge';
import { RiskBadge } from '../Common/Badge';

const typeLabels = {
  termination: { label: 'Termination', color: 'red' },
  liability: { label: 'Liability', color: 'red' },
  indemnification: { label: 'Indemnification', color: 'yellow' },
  confidentiality: { label: 'Confidentiality', color: 'blue' },
  intellectual_property: { label: 'IP', color: 'purple' },
  payment: { label: 'Payment', color: 'green' },
  warranty: { label: 'Warranty', color: 'yellow' },
  non_compete: { label: 'Non-Compete', color: 'red' },
  force_majeure: { label: 'Force Majeure', color: 'gray' },
  dispute_resolution: { label: 'Disputes', color: 'blue' },
  assignment: { label: 'Assignment', color: 'gray' },
  insurance: { label: 'Insurance', color: 'green' },
  general: { label: 'General', color: 'gray' },
};

export default function ClauseHighlighter({ clauses, onSelect }) {
  if (!clauses || clauses.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        No clauses identified
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {clauses.map((clause, idx) => {
        const typeInfo = typeLabels[clause.clause_type] || typeLabels.general;
        return (
          <div
            key={clause.id || idx}
            onClick={() => onSelect?.(clause)}
            className="p-4 rounded-lg border border-gray-200 hover:border-primary-300 cursor-pointer transition-colors hover:shadow-sm"
          >
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2">
                <Badge color={typeInfo.color}>{typeInfo.label}</Badge>
                {clause.section_number && (
                  <span className="text-xs text-gray-400">S.{clause.section_number}</span>
                )}
              </div>
              <div className="flex items-center gap-2">
                {clause.risk_score !== null && clause.risk_score !== undefined && (
                  <span className="text-xs text-gray-500">{clause.risk_score}/10</span>
                )}
                <RiskBadge level={clause.risk_level} />
              </div>
            </div>
            {clause.title && (
              <h4 className="text-sm font-medium text-gray-800 mb-1">{clause.title}</h4>
            )}
            <p className="text-xs text-gray-600 line-clamp-2">{clause.text}</p>
          </div>
        );
      })}
    </div>
  );
}
