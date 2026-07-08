'use client';
import { useState } from 'react';

// Mock Inventory Data
const INITIAL_INVENTORY = [
  { barcode: '100001001', name: 'LEGO Classic Bricks', stage: 'Available' },
  { barcode: '100001002', name: 'LEGO Classic Bricks', stage: 'With customer' },
  { barcode: '100002001', name: 'Wooden Puzzle Box', stage: 'In sanitization' },
  { barcode: '100002002', name: 'Wooden Puzzle Box', stage: 'Damaged' },
  { barcode: '100003001', name: 'Catan Junior', stage: 'In transit' },
  { barcode: '100004001', name: 'The Very Hungry Caterpillar', stage: 'Repair' },
];

const LIFECYCLE_STAGES = [
  'Available',
  'With customer',
  'In transit',
  'In sanitization',
  'Damaged',
  'Repair'
];

export default function AdminDashboard() {
  const [inventory, setInventory] = useState(INITIAL_INVENTORY);
  const [activeTab, setActiveTab] = useState('inventory');

  const getCountByStage = (stage: string) => inventory.filter(item => item.stage === stage).length;

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Admin Dashboard</h1>
        <div className="text-sm bg-blue-100 text-blue-800 px-3 py-1 rounded-full font-medium">
          Authorized Personnel Only
        </div>
      </div>

      {/* Tabs */}
      <div className="flex space-x-4 border-b border-gray-200 mb-8">
        <button
          className={`py-2 px-4 font-medium border-b-2 transition-colors ${activeTab === 'inventory' ? 'border-blue-600 text-blue-600' : 'border-transparent text-gray-500 hover:text-gray-700'}`}
          onClick={() => setActiveTab('inventory')}
        >
          Inventory Management
        </button>
        <button
          className={`py-2 px-4 font-medium border-b-2 transition-colors ${activeTab === 'reports' ? 'border-blue-600 text-blue-600' : 'border-transparent text-gray-500 hover:text-gray-700'}`}
          onClick={() => setActiveTab('reports')}
        >
          Reports & Analytics
        </button>
      </div>

      {activeTab === 'inventory' && (
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">

          {/* Stats Summary */}
          <div className="lg:col-span-1 space-y-4">
            <h2 className="text-xl font-semibold mb-4">Lifecycle Overview</h2>
            {LIFECYCLE_STAGES.map(stage => (
              <div key={stage} className="bg-white p-4 rounded-xl shadow-sm border border-gray-100 flex justify-between items-center">
                <span className="text-gray-700">{stage}</span>
                <span className="bg-gray-100 px-2 py-1 rounded-md font-bold text-gray-900">
                  {getCountByStage(stage)}
                </span>
              </div>
            ))}
          </div>

          {/* Detailed Inventory Table */}
          <div className="lg:col-span-3">
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
              <div className="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50">
                <h2 className="text-lg font-semibold">Inventory Tracker (9-Digit Barcode)</h2>
                <div className="flex gap-2">
                  <input type="text" placeholder="Scan or type barcode..." className="border border-gray-300 rounded px-3 py-1 text-sm focus:outline-none focus:border-blue-500" />
                  <button className="bg-blue-600 text-white px-3 py-1 rounded text-sm hover:bg-blue-700">Search</button>
                </div>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left">
                  <thead className="bg-gray-50 border-b border-gray-200">
                    <tr>
                      <th className="p-4 font-medium text-gray-600 text-sm">Barcode (9-Digit)</th>
                      <th className="p-4 font-medium text-gray-600 text-sm">Product Name</th>
                      <th className="p-4 font-medium text-gray-600 text-sm">Current Stage</th>
                      <th className="p-4 font-medium text-gray-600 text-sm">Update Stage</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100">
                    {inventory.map((item) => (
                      <tr key={item.barcode} className="hover:bg-gray-50 transition">
                        <td className="p-4 font-mono text-sm text-gray-800">{item.barcode}</td>
                        <td className="p-4 text-sm text-gray-800 font-medium">{item.name}</td>
                        <td className="p-4">
                          <span className={`px-2 py-1 rounded-full text-xs font-medium
                            ${item.stage === 'Available' ? 'bg-green-100 text-green-700' :
                              item.stage === 'Damaged' ? 'bg-red-100 text-red-700' :
                              item.stage === 'Repair' ? 'bg-orange-100 text-orange-700' : 'bg-blue-100 text-blue-700'}`}>
                            {item.stage}
                          </span>
                        </td>
                        <td className="p-4">
                          <select
                            className="border border-gray-300 rounded text-sm p-1 focus:outline-none focus:ring-1 focus:ring-blue-500"
                            value={item.stage}
                            onChange={(e) => {
                              const newInventory = inventory.map(i => i.barcode === item.barcode ? { ...i, stage: e.target.value } : i);
                              setInventory(newInventory);
                            }}
                          >
                            {LIFECYCLE_STAGES.map(stage => (
                              <option key={stage} value={stage}>{stage}</option>
                            ))}
                          </select>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'reports' && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <h3 className="text-lg font-semibold mb-2 text-red-600">Damaged Items Report</h3>
            <p className="text-3xl font-bold text-gray-900 mb-2">{getCountByStage('Damaged')}</p>
            <p className="text-sm text-gray-500">Items requiring assessment or disposal.</p>
            <button className="mt-4 text-blue-600 text-sm font-medium hover:underline">View Details &rarr;</button>
          </div>
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <h3 className="text-lg font-semibold mb-2 text-orange-600">Repair Queue</h3>
            <p className="text-3xl font-bold text-gray-900 mb-2">{getCountByStage('Repair')}</p>
            <p className="text-sm text-gray-500">Items currently being fixed.</p>
            <button className="mt-4 text-blue-600 text-sm font-medium hover:underline">View Details &rarr;</button>
          </div>
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <h3 className="text-lg font-semibold mb-2 text-green-600">Utilization Rate</h3>
            <p className="text-3xl font-bold text-gray-900 mb-2">
              {Math.round((getCountByStage('With customer') + getCountByStage('In transit')) / inventory.length * 100)}%
            </p>
            <p className="text-sm text-gray-500">Inventory currently deployed vs total.</p>
            <button className="mt-4 text-blue-600 text-sm font-medium hover:underline">View Details &rarr;</button>
          </div>
        </div>
      )}

    </div>
  );
}
