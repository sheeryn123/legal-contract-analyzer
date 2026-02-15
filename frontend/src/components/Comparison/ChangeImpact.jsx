import { AlertTriangle, TrendingUp, TrendingDown, Minus } from 'lucide-react';

export default function ChangeImpact({ comparisonResult }) {
  if (!comparisonResult) return null;

  const { impact_summary = {}, risk_delta = {}, overall_similarity } = comparisonResult;

  const trendIcon = (direction) => {
    if (direction === 'increased') return <TrendingUp className="w-4 h-4 text-red-500" />;
    if (direction === 'decreased') return <TrendingDown className="w-4 h-4 text-green-500" />;
    return <Minus className="w-4 h-4 text-gray-400" />;
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="card p-4 text-center">
          <div className="text-2xl font-bold text-gray-900">
            {(overall_similarity * 100).toFixed(1)}%
          </div>
          <div className="text-xs text-gray-500">Overall Similarity</div>
        </div>
        <div className="card p-4 text-center">
          <div className="text-2xl font-bold text-green-600">
            {comparisonResult.additions || 0}
          </div>
          <div className="text-xs text-gray-500">Additions</div>
        </div>
        <div className="card p-4 text-center">
          <div className="text-2xl font-bold text-red-600">
            {comparisonResult.deletions || 0}
          </div>
          <div className="text-xs text-gray-500">Deletions</div>
        </div>
        <div className="card p-4 text-center">
          <div className="text-2xl font-bold text-yellow-600">
            {comparisonResult.modifications || 0}
          </div>
          <div className="text-xs text-gray-500">Modifications</div>
        </div>
      </div>

      <div className="card p-6">
        <h3 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <AlertTriangle className="w-5 h-5 text-yellow-500" />
          Change Impact Summary
        </h3>
        <div className="grid grid-cols-4 gap-3">
          <div className="text-center p-3 bg-red-50 rounded-lg">
            <div className="text-xl font-bold text-red-600">
              {impact_summary.critical_changes || 0}
            </div>
            <div className="text-xs text-red-600">Critical</div>
          </div>
          <div className="text-center p-3 bg-orange-50 rounded-lg">
            <div className="text-xl font-bold text-orange-600">
              {impact_summary.high_changes || 0}
            </div>
            <div className="text-xs text-orange-600">High</div>
          </div>
          <div className="text-center p-3 bg-yellow-50 rounded-lg">
            <div className="text-xl font-bold text-yellow-600">
              {impact_summary.medium_changes || 0}
            </div>
            <div className="text-xs text-yellow-600">Medium</div>
          </div>
          <div className="text-center p-3 bg-green-50 rounded-lg">
            <div className="text-xl font-bold text-green-600">
              {impact_summary.low_changes || 0}
            </div>
            <div className="text-xs text-green-600">Low</div>
          </div>
        </div>
      </div>

      {risk_delta && risk_delta.by_clause_type && (
        <div className="card p-6">
          <h3 className="font-semibold text-gray-900 mb-4">Risk Changes by Clause Type</h3>
          <div className="flex items-center justify-between mb-4 text-sm">
            <span className="text-gray-500">
              Overall: {risk_delta.overall_old}/10 → {risk_delta.overall_new}/10
            </span>
            <span className={`font-medium ${
              risk_delta.overall_delta > 0 ? 'text-red-600' :
              risk_delta.overall_delta < 0 ? 'text-green-600' : 'text-gray-500'
            }`}>
              {risk_delta.overall_delta > 0 ? '+' : ''}{risk_delta.overall_delta}
            </span>
          </div>
          <div className="space-y-2">
            {Object.entries(risk_delta.by_clause_type).map(([type, data]) => (
              <div key={type} className="flex items-center justify-between py-2 border-b border-gray-100 last:border-0">
                <span className="text-sm text-gray-600 capitalize">
                  {type.replace('_', ' ')}
                </span>
                <div className="flex items-center gap-3">
                  <span className="text-xs text-gray-500">
                    {data.old_score} → {data.new_score}
                  </span>
                  <div className="flex items-center gap-1">
                    {trendIcon(data.direction)}
                    <span className={`text-xs font-medium ${
                      data.delta > 0 ? 'text-red-600' :
                      data.delta < 0 ? 'text-green-600' : 'text-gray-400'
                    }`}>
                      {data.delta > 0 ? '+' : ''}{data.delta}
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
