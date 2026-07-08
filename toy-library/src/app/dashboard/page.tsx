export default function Dashboard() {
  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8 text-gray-900">My Dashboard</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">

        {/* Left Column: Subscription & Notifications */}
        <div className="lg:col-span-1 space-y-8">

          {/* Active Subscription Status */}
          <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
            <h2 className="text-xl font-semibold mb-4 border-b pb-2">Subscription Status</h2>
            <div className="mb-4">
              <div className="text-sm text-gray-500 mb-1">Current Plan</div>
              <div className="text-xl font-bold text-blue-600">Half-Yearly (6 Months)</div>
            </div>
            <div className="mb-4">
              <div className="text-sm text-gray-500 mb-1">Renewal Date</div>
              <div className="font-medium">October 15, 2024</div>
            </div>
            <div className="mb-6">
              <div className="text-sm text-gray-500 mb-1">Status</div>
              <div className="inline-block px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm font-medium">Active</div>
            </div>
            <button className="w-full py-2 bg-gray-100 text-gray-700 font-medium rounded-lg hover:bg-gray-200 transition">
              Pause Subscription
            </button>
            <p className="text-xs text-gray-500 mt-2 text-center">Pause anytime for an unlimited period.</p>
          </div>

          {/* Notifications */}
          <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
            <h2 className="text-xl font-semibold mb-4 border-b pb-2">Notifications</h2>
            <div className="space-y-4">
              <div className="flex gap-3">
                <div className="text-blue-500 mt-1">📫</div>
                <div>
                  <div className="font-medium text-sm">Delivery Scheduled</div>
                  <div className="text-xs text-gray-500">Your next swap is arriving on Aug 12.</div>
                </div>
              </div>
              <div className="flex gap-3">
                <div className="text-orange-500 mt-1">⚠️</div>
                <div>
                  <div className="font-medium text-sm">Swap Reminder</div>
                  <div className="text-xs text-gray-500">You have 1 unused swap this month. It will lapse if not used.</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Swaps & Rental History */}
        <div className="lg:col-span-2 space-y-8">

          {/* Swaps Overview */}
          <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
            <h2 className="text-xl font-semibold mb-4 border-b pb-2">This Month's Swaps</h2>
            <div className="flex items-center justify-between mb-6">
              <div>
                <div className="text-3xl font-bold text-gray-900">1 <span className="text-lg text-gray-500 font-normal">/ 2</span></div>
                <div className="text-sm text-gray-500">Deliveries used this month</div>
              </div>
              <button className="bg-blue-600 text-white px-6 py-3 rounded-xl font-semibold hover:bg-blue-700 transition shadow-md">
                Request Next Delivery
              </button>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2.5">
              <div className="bg-blue-600 h-2.5 rounded-full" style={{ width: '50%' }}></div>
            </div>
          </div>

          {/* Rental Queue / Current Items */}
          <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
            <h2 className="text-xl font-semibold mb-4 border-b pb-2">Currently At Home</h2>
            <div className="flex items-center p-4 border border-gray-100 rounded-xl mb-4 bg-gray-50">
              <div className="w-16 h-16 bg-gray-200 rounded-lg mr-4 flex-shrink-0 flex items-center justify-center text-gray-400 text-xs">IMG</div>
              <div className="flex-1">
                <h4 className="font-semibold text-gray-800">LEGO Classic Bricks</h4>
                <div className="text-sm text-gray-500">Received: Aug 1, 2024</div>
              </div>
              <div className="text-right">
                <div className="text-sm font-medium text-orange-600">Return by: Aug 15</div>
              </div>
            </div>
            <div className="flex items-center p-4 border border-gray-100 rounded-xl bg-gray-50">
              <div className="w-16 h-16 bg-gray-200 rounded-lg mr-4 flex-shrink-0 flex items-center justify-center text-gray-400 text-xs">IMG</div>
              <div className="flex-1">
                <h4 className="font-semibold text-gray-800">The Very Hungry Caterpillar</h4>
                <div className="text-sm text-gray-500">Received: Aug 1, 2024</div>
              </div>
              <div className="text-right">
                <div className="text-sm font-medium text-orange-600">Return by: Aug 15</div>
              </div>
            </div>
          </div>

          {/* Rental History */}
          <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
            <h2 className="text-xl font-semibold mb-4 border-b pb-2">Past Rentals</h2>
            <div className="space-y-4">
              <div className="flex justify-between items-center py-2 border-b border-gray-50 last:border-0">
                <div>
                  <div className="font-medium text-gray-800">Wooden Puzzle Box</div>
                  <div className="text-xs text-gray-500">Rented: Jul 10 - Jul 25, 2024</div>
                </div>
                <span className="text-sm text-green-600 bg-green-50 px-2 py-1 rounded">Returned</span>
              </div>
              <div className="flex justify-between items-center py-2 border-b border-gray-50 last:border-0">
                <div>
                  <div className="font-medium text-gray-800">Catan Junior</div>
                  <div className="text-xs text-gray-500">Rented: Jun 20 - Jul 5, 2024</div>
                </div>
                <span className="text-sm text-green-600 bg-green-50 px-2 py-1 rounded">Returned</span>
              </div>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
}
