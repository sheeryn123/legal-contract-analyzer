import { RiskBadge } from '../Common/Badge';
import { AlertTriangle, Shield, TrendingUp, AlertCircle } from 'lucide-react';

export default function RiskDashboard({ contract, clauses = [] }) {
  const riskScore = contract?.overall_risk_score || 0;
  const riskLevel = contract?.risk_level || 'low';

  const riskCounts = clauses.reduce(
    (acc, c) => {
      const level = c.risk_level || 'low';
      acc[level] = (acc[level] || 0) + 1;
      return acc;
    },
    { critical: 0, high: 0, medium: 0, low: 0 }
  );

  const clauseTypeRisks = {};
  clauses.forEach((c) => {
    const type = c.clause_type;
    if (!clauseTypeRisks[type]) {
      clauseTypeRisks[type] = { scores: [], maxLevel: 'low' };
    }
    if (c.risk_score !== null) clauseTypeRisks[type].scores.push(c.risk_score);
    const levels = ['low', 'medium', 'high', 'critical'];
    if (levels.indexOf(c.risk_level) > levels.indexOf(clauseTypeRisks[type].maxLevel)) {
      clauseTypeRisks[type].maxLevel = c.risk_level;
    }
  });

  const riskColorMap = {
    critical: 'text-red-600',
    high: 'text-orange-600',
    medium: 'text-yellow-600',
    low: 'text-green-600',
  };

  const riskBgMap = {
    critical: 'bg-red-50 border-red-200',
    high: 'bg-orange-50 border-orange-200',
    medium: 'bg-yellow-50 border-yellow-200',
    low: 'bg-green-50 border-green-200',
  };

  const scorePercentage = Math.min((riskScore / 10) * 100, 100);

  return (
    <div className="space-y-6">
      <div className={`card p-6 border-2 ${riskBgMap[riskLevel]}`}>
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold text-gray-900">Overall Risk Assessment</h3>
            <p className="text-sm text-gray-500 mt-1">Based on {clauses.length} analyzed clauses</p>
          </div>
          <div className="text-right">
            <div className={`text-4xl font-bold ${riskColorMap[riskLevel]}`}>
              {riskScore}
              <span className="text-lg text-gray-400">/10</span>
            </div>
            <RiskBadge level={riskLevel} />
          </div>
        </div>

        <div className="mt-4">
          <div className="w-full bg-gray-200 rounded-full h-3">
            <div
              className={`h-3 rounded-full transition-all duration-500 ${
                riskLevel === 'critical' ? 'bg-red-500' :
                riskLevel === 'high' ? 'bg-orange-500' :
                riskLevel === 'medium' ? 'bg-yellow-500' : 'bg-green-500'
              }`}
              style={{ width: `${scorePercentage}%` }}
            />
          </div>
        </div>
      </div>

      <div className="grid grid-cols-4 gap-4">
        <div className="card p-4 text-center">
          <AlertCircle className="w-6 h-6 text-red-500 mx-auto mb-2" />
          <div className="text-2xl font-bold text-red-600">{riskCounts.critical}</div>
          <div className="text-xs text-gray-500">Critical</div>
        </div>
        <div className="card p-4 text-center">
          <AlertTriangle className="w-6 h-6 text-orange-500 mx-auto mb-2" />
          <div className="text-2xl font-bold text-orange-600">{riskCounts.high}</div>
          <div className="text-xs text-gray-500">High</div>
        </div>
        <div className="card p-4 text-center">
          <TrendingUp className="w-6 h-6 text-yellow-500 mx-auto mb-2" />
          <div className="text-2xl font-bold text-yellow-600">{riskCounts.medium}</div>
          <div className="text-xs text-gray-500">Medium</div>
        </div>
        <div className="card p-4 text-center">
          <Shield className="w-6 h-6 text-green-500 mx-auto mb-2" />
          <div className="text-2xl font-bold text-green-600">{riskCounts.low}</div>
          <div className="text-xs text-gray-500">Low</div>
        </div>
      </div>

      <div className="card p-6">
        <h3 className="font-semibold text-gray-900 mb-4">Risk by Clause Type</h3>
        <div className="space-y-3">
          {Object.entries(clauseTypeRisks)
            .sort((a, b) => {
              const avgA = a[1].scores.length ? a[1].scores.reduce((s, v) => s + v, 0) / a[1].scores.length : 0;
              const avgB = b[1].scores.length ? b[1].scores.reduce((s, v) => s + v, 0) / b[1].scores.length : 0;
              return avgB - avgA;
            })
            .map(([type, data]) => {
              const avg = data.scores.length
                ? (data.scores.reduce((s, v) => s + v, 0) / data.scores.length).toFixed(1)
                : 0;
              const pct = Math.min((avg / 10) * 100, 100);
              return (
                <div key={type} className="flex items-center gap-3">
                  <span className="text-sm text-gray-600 w-36 capitalize">
                    {type.replace('_', ' ')}
                  </span>
                  <div className="flex-1 bg-gray-100 rounded-full h-2">
                    <div
                      className={`h-2 rounded-full ${
                        avg >= 7 ? 'bg-red-500' : avg >= 4 ? 'bg-yellow-500' : 'bg-green-500'
                      }`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                  <span className="text-sm font-medium text-gray-700 w-12 text-right">
                    {avg}/10
                  </span>
                  <RiskBadge level={data.maxLevel} />
                </div>
              );
            })}
        </div>
      </div>

      {contract?.summary && (
        <div className="card p-6">
          <h3 className="font-semibold text-gray-900 mb-3">Executive Summary</h3>
          <p className="text-sm text-gray-700 whitespace-pre-wrap leading-relaxed">
            {contract.summary}
          </p>
        </div>
      )}
    </div>
  );
}
