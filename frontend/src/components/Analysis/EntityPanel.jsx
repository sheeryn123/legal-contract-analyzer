import { useMemo } from 'react';
import Badge from '../Common/Badge';
import { Building2, User, Calendar, DollarSign, Clock, Percent, Gavel } from 'lucide-react';

const entityIcons = {
  ORGANIZATION: Building2,
  PERSON: User,
  DATE: Calendar,
  MONETARY_AMOUNT: DollarSign,
  DURATION: Clock,
  PERCENTAGE: Percent,
  OBLIGATION: Gavel,
  PROHIBITION: Gavel,
  GOVERNING_LAW: Gavel,
  LOCATION: Building2,
};

const entityColors = {
  ORGANIZATION: 'blue',
  PERSON: 'green',
  DATE: 'yellow',
  MONETARY_AMOUNT: 'green',
  DURATION: 'purple',
  PERCENTAGE: 'yellow',
  OBLIGATION: 'red',
  PROHIBITION: 'red',
  GOVERNING_LAW: 'blue',
  LOCATION: 'gray',
};

export default function EntityPanel({ entities = [] }) {
  const grouped = useMemo(() => {
    const groups = {};
    entities.forEach((e) => {
      const type = e.entity_type;
      if (!groups[type]) groups[type] = [];
      const exists = groups[type].some((x) => x.text === e.text);
      if (!exists) groups[type].push(e);
    });
    return groups;
  }, [entities]);

  if (entities.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500 text-sm">
        No entities extracted
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold text-gray-900">Extracted Entities</h3>
        <Badge color="blue">{entities.length} total</Badge>
      </div>

      {Object.entries(grouped).map(([type, items]) => {
        const Icon = entityIcons[type] || Building2;
        const color = entityColors[type] || 'gray';

        return (
          <div key={type} className="card p-4">
            <div className="flex items-center gap-2 mb-3">
              <Icon className="w-4 h-4 text-gray-500" />
              <h4 className="text-sm font-medium text-gray-700 capitalize">
                {type.replace(/_/g, ' ').toLowerCase()}
              </h4>
              <Badge color={color}>{items.length}</Badge>
            </div>
            <div className="flex flex-wrap gap-2">
              {items.slice(0, 15).map((entity, idx) => (
                <span
                  key={idx}
                  className="inline-flex items-center px-2 py-1 rounded text-xs bg-gray-50 border border-gray-200 text-gray-700"
                  title={`Confidence: ${entity.confidence ? (entity.confidence * 100).toFixed(0) + '%' : 'N/A'}`}
                >
                  {entity.text.length > 60 ? entity.text.substring(0, 60) + '...' : entity.text}
                </span>
              ))}
              {items.length > 15 && (
                <span className="text-xs text-gray-400 py-1">
                  +{items.length - 15} more
                </span>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
