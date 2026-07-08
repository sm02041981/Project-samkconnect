import Link from 'next/link';

// Mock Data for individual item
const getMockItem = (id: string) => {
  return {
    id: id,
    barcode: `${id}001`, // 9-digit barcode (6 digit ID + 3 digit unit)
    name: 'LEGO Classic Bricks',
    category: 'STEM',
    age: '4-99',
    type: 'Toy',
    availability: 'Available',
    description: 'A classic set of LEGO bricks to inspire open-ended building play. Includes a wide range of colors and special pieces like windows, doors, wheels, and eyes.',
    learningBenefits: [
      'Enhances fine motor skills',
      'Encourages creativity and imagination',
      'Develops problem-solving abilities',
      'Teaches basic spatial awareness and engineering concepts'
    ],
    totalUnits: 5,
    availableUnits: 2
  };
};

export default async function ProductDetail({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const item = getMockItem(id);

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-4">
        <Link href="/catalog" className="text-blue-600 hover:underline">&larr; Back to Catalog</Link>
      </div>

      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden flex flex-col md:flex-row">
        {/* Image Gallery Placeholder */}
        <div className="w-full md:w-1/2 bg-gray-100 flex items-center justify-center p-12 min-h-[400px]">
          <div className="text-gray-400 text-center">
            <div className="text-6xl mb-4">📷</div>
            <p className="text-lg">Image Gallery</p>
          </div>
        </div>

        {/* Product Details */}
        <div className="w-full md:w-1/2 p-8 md:p-12 flex flex-col">
          <div className="text-sm font-semibold text-blue-600 tracking-wider uppercase mb-2">
            {item.category} • {item.type}
          </div>
          <h1 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">{item.name}</h1>

          <div className="flex items-center gap-4 mb-6 pb-6 border-b border-gray-100">
            <span className="bg-gray-100 px-3 py-1 rounded-full text-sm font-medium text-gray-700">Age: {item.age}</span>
            <span className={`px-3 py-1 rounded-full text-sm font-medium ${item.availability === 'Available' ? 'bg-green-100 text-green-700' : 'bg-orange-100 text-orange-700'}`}>
              {item.availability}
            </span>
          </div>

          <div className="mb-6">
            <h3 className="text-lg font-semibold mb-2">Description</h3>
            <p className="text-gray-600 leading-relaxed">{item.description}</p>
          </div>

          <div className="mb-8">
            <h3 className="text-lg font-semibold mb-2">Learning Benefits</h3>
            <ul className="list-disc pl-5 text-gray-600 space-y-1">
              {item.learningBenefits.map((benefit, index) => (
                <li key={index}>{benefit}</li>
              ))}
            </ul>
          </div>

          <div className="mt-auto space-y-4">
            <div className="bg-gray-50 p-4 rounded-lg flex justify-between items-center text-sm text-gray-600">
              <div>
                <span className="font-semibold text-gray-800">Barcode ID: </span>
                <span className="font-mono bg-white px-2 py-1 border rounded">{item.barcode}</span>
              </div>
              <div>
                Units Available: <span className="font-semibold">{item.availableUnits}/{item.totalUnits}</span>
              </div>
            </div>

            <button
              className={`w-full py-4 rounded-xl text-lg font-semibold transition shadow-md ${
                item.availability === 'Available'
                  ? 'bg-blue-600 text-white hover:bg-blue-700'
                  : 'bg-gray-300 text-gray-500 cursor-not-allowed'
              }`}
              disabled={item.availability !== 'Available'}
            >
              {item.availability === 'Available' ? 'Add to Rental Queue' : 'Currently Unavailable'}
            </button>
            <p className="text-center text-sm text-gray-500">Rentals are available for a 15-day period.</p>
          </div>
        </div>
      </div>
    </div>
  );
}
