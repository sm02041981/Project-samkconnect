import Link from 'next/link';

export default function Subscribe() {
  return (
    <div className="container mx-auto px-4 py-16">
      <div className="text-center max-w-3xl mx-auto mb-16">
        <h1 className="text-4xl font-bold text-gray-900 mb-6">Choose Your Subscription Plan</h1>
        <p className="text-xl text-gray-600">
          Unlock unlimited playtime. Every plan includes 2 swap deliveries per month and the ability to pause your subscription anytime.
        </p>
      </div>

      {/* Pricing Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-6xl mx-auto mb-20">
        {/* 3 Months */}
        <div className="bg-white rounded-2xl shadow-sm border border-gray-200 overflow-hidden flex flex-col">
          <div className="p-8 flex-1">
            <h2 className="text-2xl font-bold text-gray-800 mb-2">Quarterly</h2>
            <div className="text-gray-500 mb-6">3 Months Plan</div>
            <div className="text-4xl font-bold text-blue-600 mb-6">$45<span className="text-lg text-gray-500 font-normal">/mo</span></div>
            <ul className="space-y-4 mb-8 text-gray-600">
              <li className="flex items-center">✅ <span className="ml-2">2 Swap deliveries per month</span></li>
              <li className="flex items-center">✅ <span className="ml-2">15 days rental period</span></li>
              <li className="flex items-center">✅ <span className="ml-2">Unlimited pause option</span></li>
              <li className="flex items-center">✅ <span className="ml-2">No delay fines</span></li>
            </ul>
          </div>
          <div className="p-6 bg-gray-50 border-t border-gray-100">
            <Link href="/dashboard" className="block w-full text-center bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition">
              Subscribe Now
            </Link>
          </div>
        </div>

        {/* 6 Months (Popular) */}
        <div className="bg-white rounded-2xl shadow-xl border-2 border-blue-500 overflow-hidden flex flex-col relative transform md:-translate-y-4">
          <div className="bg-blue-500 text-white text-center py-2 text-sm font-bold uppercase tracking-wider">
            Most Popular
          </div>
          <div className="p-8 flex-1">
            <h2 className="text-2xl font-bold text-gray-800 mb-2">Half-Yearly</h2>
            <div className="text-gray-500 mb-6">6 Months Plan</div>
            <div className="text-4xl font-bold text-blue-600 mb-6">$39<span className="text-lg text-gray-500 font-normal">/mo</span></div>
            <ul className="space-y-4 mb-8 text-gray-600">
              <li className="flex items-center">✅ <span className="ml-2">2 Swap deliveries per month</span></li>
              <li className="flex items-center">✅ <span className="ml-2">15 days rental period</span></li>
              <li className="flex items-center">✅ <span className="ml-2">Unlimited pause option</span></li>
              <li className="flex items-center">✅ <span className="ml-2">No delay fines</span></li>
              <li className="flex items-center">⭐ <span className="ml-2 font-medium text-blue-600">Save 15% overall</span></li>
            </ul>
          </div>
          <div className="p-6 bg-gray-50 border-t border-gray-100">
            <Link href="/dashboard" className="block w-full text-center bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition shadow-md">
              Subscribe Now
            </Link>
          </div>
        </div>

        {/* 12 Months */}
        <div className="bg-white rounded-2xl shadow-sm border border-gray-200 overflow-hidden flex flex-col">
          <div className="p-8 flex-1">
            <h2 className="text-2xl font-bold text-gray-800 mb-2">Annually</h2>
            <div className="text-gray-500 mb-6">12 Months Plan</div>
            <div className="text-4xl font-bold text-blue-600 mb-6">$29<span className="text-lg text-gray-500 font-normal">/mo</span></div>
            <ul className="space-y-4 mb-8 text-gray-600">
              <li className="flex items-center">✅ <span className="ml-2">2 Swap deliveries per month</span></li>
              <li className="flex items-center">✅ <span className="ml-2">15 days rental period</span></li>
              <li className="flex items-center">✅ <span className="ml-2">Unlimited pause option</span></li>
              <li className="flex items-center">✅ <span className="ml-2">No delay fines</span></li>
              <li className="flex items-center">⭐ <span className="ml-2 font-medium text-blue-600">Best Value (Save 35%)</span></li>
            </ul>
          </div>
          <div className="p-6 bg-gray-50 border-t border-gray-100">
            <Link href="/dashboard" className="block w-full text-center bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition">
              Subscribe Now
            </Link>
          </div>
        </div>
      </div>

      {/* Comparison Table */}
      <div className="max-w-4xl mx-auto">
        <h2 className="text-2xl font-bold text-center mb-8">Plan Features Comparison</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left bg-white border border-gray-200 rounded-xl shadow-sm">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="p-4 font-semibold text-gray-700">Feature</th>
                <th className="p-4 font-semibold text-gray-700 text-center">Quarterly (3 Mo)</th>
                <th className="p-4 font-semibold text-gray-700 text-center">Half-Yearly (6 Mo)</th>
                <th className="p-4 font-semibold text-gray-700 text-center">Annually (12 Mo)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              <tr>
                <td className="p-4 text-gray-800">Swap Deliveries</td>
                <td className="p-4 text-center text-gray-600">2 per month</td>
                <td className="p-4 text-center text-gray-600">2 per month</td>
                <td className="p-4 text-center text-gray-600">2 per month</td>
              </tr>
              <tr>
                <td className="p-4 text-gray-800">Rental Period</td>
                <td className="p-4 text-center text-gray-600">15 days</td>
                <td className="p-4 text-center text-gray-600">15 days</td>
                <td className="p-4 text-center text-gray-600">15 days</td>
              </tr>
              <tr>
                <td className="p-4 text-gray-800">Delay Fines</td>
                <td className="p-4 text-center text-green-600 font-medium">None</td>
                <td className="p-4 text-center text-green-600 font-medium">None</td>
                <td className="p-4 text-center text-green-600 font-medium">None</td>
              </tr>
              <tr>
                <td className="p-4 text-gray-800">Pause Subscription</td>
                <td className="p-4 text-center text-gray-600">Unlimited period</td>
                <td className="p-4 text-center text-gray-600">Unlimited period</td>
                <td className="p-4 text-center text-gray-600">Unlimited period</td>
              </tr>
              <tr className="bg-blue-50">
                <td className="p-4 text-gray-800 font-semibold">Total Cost</td>
                <td className="p-4 text-center font-bold text-gray-900">$135</td>
                <td className="p-4 text-center font-bold text-gray-900">$234</td>
                <td className="p-4 text-center font-bold text-gray-900">$348</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
