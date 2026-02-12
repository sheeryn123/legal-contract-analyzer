import { NavLink } from 'react-router-dom';
import { clsx } from 'clsx';
import {
  LayoutDashboard, FileText, BarChart3, GitCompare,
  Shield, Users, FileOutput, Scale,
} from 'lucide-react';

const navItems = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/contracts', icon: FileText, label: 'Contracts' },
  { to: '/comparison', icon: GitCompare, label: 'Compare' },
  { to: '/risk-rules', icon: Shield, label: 'Risk Rules' },
  { to: '/reports', icon: FileOutput, label: 'Reports' },
  { to: '/team', icon: Users, label: 'Team' },
];

export default function Sidebar() {
  return (
    <aside className="w-64 bg-white border-r border-gray-200 min-h-screen flex flex-col">
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center gap-2">
          <Scale className="w-8 h-8 text-primary-600" />
          <div>
            <h1 className="text-lg font-bold text-gray-900">ContractIQ</h1>
            <p className="text-xs text-gray-500">Legal Contract Analyzer</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 px-4 py-6 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                isActive
                  ? 'bg-primary-50 text-primary-700'
                  : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
              )
            }
          >
            <item.icon className="w-5 h-5" />
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-gray-200">
        <div className="bg-primary-50 rounded-lg p-3">
          <p className="text-xs text-primary-700 font-medium">Contract Analyzer v1.0</p>
          <p className="text-xs text-primary-500 mt-1">AI-powered analysis</p>
        </div>
      </div>
    </aside>
  );
}
