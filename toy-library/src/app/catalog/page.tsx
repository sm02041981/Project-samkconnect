import Link from 'next/link';

// Mock Data
const CATALOG_ITEMS = [
  { id: '100001', name: 'LEGO Classic Bricks', category: 'STEM', age: '4-99', type: 'Toy', availability: 'Available' },
  { id: '100002', name: 'Wooden Puzzle Box', category: 'Puzzles', age: '3-5', type: 'Toy', availability: 'With customer' },
  { id: '100003', name: 'Catan Junior', category: 'Board Games', age: '6+', type: 'Toy', availability: 'Available' },
  { id: '100004', name: 'The Very Hungry Caterpillar', category: 'Books', age: '0-3', type: 'Book', availability: 'In transit' },
  { id: '100005', name: 'Watercolor Paint Set', category: 'Art Supplies', age: '5+', type: 'Activity', availability: 'Available' },
  { id: '100006', name: 'Snap Circuits Basic', category: 'STEM', age: '8+', type: 'Toy', availability: 'In sanitization' },
];

export default function Catalog() {
  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8">Catalog</h1>

      <div className="flex flex-col md:flex-row gap-8">
        {/* Filters Sidebar */}
        <aside className="w-full md:w-1/4">
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 sticky top-4">
            <h2 className="text-xl font-semibold mb-4">Filters</h2>

            <div className="mb-6">
              <h3 className="font-medium text-gray-700 mb-2">Categories</h3>
              <ul className="space-y-2">
                <li><label className="flex items-center"><input type="checkbox" className="mr-2" /> STEM</label></li>
                <li><label className="flex items-center"><input type="checkbox" className="mr-2" /> Puzzles</label></li>
                <li><label className="flex items-center"><input type="checkbox" className="mr-2" /> Board Games</label></li>
                <li><label className="flex items-center"><input type="checkbox" className="mr-2" /> Books</label></li>
                <li><label className="flex items-center"><input type="checkbox" className="mr-2" /> Art Supplies</label></li>
              </ul>
            </div>

            <div className="mb-6">
              <h3 className="font-medium text-gray-700 mb-2">Age Group</h3>
              <ul className="space-y-2">
                <li><label className="flex items-center"><input type="checkbox" className="mr-2" /> 0-3 Years</label></li>
                <li><label className="flex items-center"><input type="checkbox" className="mr-2" /> 3-5 Years</label></li>
                <li><label className="flex items-center"><input type="checkbox" className="mr-2" /> 6-8 Years</label></li>
                <li><label className="flex items-center"><input type="checkbox" className="mr-2" /> 8+ Years</label></li>
              </ul>
            </div>

            <div>
              <h3 className="font-medium text-gray-700 mb-2">Availability</h3>
              <ul className="space-y-2">
                <li><label className="flex items-center"><input type="checkbox" className="mr-2" /> Available Now</label></li>
              </ul>
            </div>
          </div>
        </aside>

        {/* Product Grid */}
        <div className="w-full md:w-3/4">
          {/* Search Bar */}
          <div className="mb-6">
            <input
              type="text"
              placeholder="Search toys, books, categories..."
              className="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {CATALOG_ITEMS.map((item) => (
              <div key={item.id} className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden flex flex-col">
                <div className="h-48 bg-gray-200 flex items-center justify-center text-gray-400">
                  Image Placeholder
                </div>
                <div className="p-4 flex-1 flex flex-col">
                  <div className="text-xs text-blue-600 font-semibold mb-1 uppercase tracking-wider">{item.category}</div>
                  <h3 className="text-lg font-semibold mb-1">{item.name}</h3>
                  <div className="text-sm text-gray-500 mb-3 flex gap-2">
                    <span>Age: {item.age}</span>
                    <span>•</span>
                    <span>{item.type}</span>
                  </div>

                  <div className="mt-auto pt-4 border-t border-gray-100 flex items-center justify-between">
                    <span className={`text-sm font-medium ${item.availability === 'Available' ? 'text-green-600' : 'text-orange-500'}`}>
                      {item.availability}
                    </span>
                    <Link href={`/catalog/${item.id}`} className="text-blue-600 font-medium hover:underline">
                      View
                    </Link>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
