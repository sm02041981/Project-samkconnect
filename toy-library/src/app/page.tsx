import Link from 'next/link';

export default function Home() {
  return (
    <div className="flex flex-col gap-16 pb-16">
      {/* Hero Banner */}
      <section className="bg-blue-50 py-20 px-4 text-center">
        <h1 className="text-4xl md:text-6xl font-bold text-gray-900 mb-6">
          Endless Play, Zero Clutter.
        </h1>
        <p className="text-lg md:text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
          Join our subscription-based toy and book library. Get new, clean, and educational toys delivered to your door every 15 days.
        </p>
        <Link href="/subscribe" className="bg-blue-600 text-white px-8 py-4 rounded-full text-lg font-semibold hover:bg-blue-700 transition shadow-lg">
          Subscribe Now
        </Link>
      </section>

      {/* Highlights */}
      <section className="container mx-auto px-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 text-center">
          <div className="p-6 bg-white shadow-sm rounded-xl border border-gray-100">
            <div className="text-4xl mb-4">🏠</div>
            <h3 className="text-xl font-semibold mb-2">Clutter-Free Home</h3>
            <p className="text-gray-600">Return toys when your kids outgrow them. Keep your space clean and organized.</p>
          </div>
          <div className="p-6 bg-white shadow-sm rounded-xl border border-gray-100">
            <div className="text-4xl mb-4">💰</div>
            <h3 className="text-xl font-semibold mb-2">Affordable</h3>
            <p className="text-gray-600">Access thousands of premium toys and books for a fraction of the cost.</p>
          </div>
          <div className="p-6 bg-white shadow-sm rounded-xl border border-gray-100">
            <div className="text-4xl mb-4">🧠</div>
            <h3 className="text-xl font-semibold mb-2">Educational</h3>
            <p className="text-gray-600">Curated STEM and learning materials designed for child development.</p>
          </div>
        </div>
      </section>

      {/* Featured Carousel Placeholder */}
      <section className="container mx-auto px-4">
        <h2 className="text-3xl font-bold text-center mb-10">Featured Toys & Books</h2>
        <div className="flex overflow-x-auto space-x-6 pb-4">
          {[1, 2, 3, 4].map((item) => (
            <div key={item} className="min-w-[250px] bg-white rounded-xl shadow-md overflow-hidden flex-shrink-0">
              <div className="h-48 bg-gray-200 w-full flex items-center justify-center text-gray-400">
                Image Placeholder
              </div>
              <div className="p-4">
                <h4 className="font-semibold text-lg mb-1">Educational Toy {item}</h4>
                <p className="text-sm text-gray-500 mb-3">Age: 3-5 Years</p>
                <Link href="/catalog" className="text-blue-600 font-medium hover:underline">View Details</Link>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section className="bg-gray-50 py-16 px-4">
        <div className="container mx-auto">
          <h2 className="text-3xl font-bold text-center mb-12">How It Works</h2>
          <div className="flex flex-col md:flex-row justify-between items-center gap-8 relative">
            <div className="flex-1 text-center relative z-10">
              <div className="w-16 h-16 bg-blue-600 text-white rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4 border-4 border-white shadow-md">1</div>
              <h4 className="font-semibold">Subscribe</h4>
              <p className="text-sm text-gray-600 mt-2">Choose a membership plan.</p>
            </div>
            <div className="flex-1 text-center relative z-10">
              <div className="w-16 h-16 bg-blue-600 text-white rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4 border-4 border-white shadow-md">2</div>
              <h4 className="font-semibold">Select</h4>
              <p className="text-sm text-gray-600 mt-2">Pick your toys and books.</p>
            </div>
            <div className="flex-1 text-center relative z-10">
              <div className="w-16 h-16 bg-blue-600 text-white rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4 border-4 border-white shadow-md">3</div>
              <h4 className="font-semibold">Receive</h4>
              <p className="text-sm text-gray-600 mt-2">Get safe & clean delivery.</p>
            </div>
            <div className="flex-1 text-center relative z-10">
              <div className="w-16 h-16 bg-blue-600 text-white rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4 border-4 border-white shadow-md">4</div>
              <h4 className="font-semibold">Play</h4>
              <p className="text-sm text-gray-600 mt-2">Enjoy for 15 days.</p>
            </div>
            <div className="flex-1 text-center relative z-10">
              <div className="w-16 h-16 bg-blue-600 text-white rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4 border-4 border-white shadow-md">5</div>
              <h4 className="font-semibold">Return & Swap</h4>
              <p className="text-sm text-gray-600 mt-2">Exchange for new ones!</p>
            </div>
          </div>
        </div>
      </section>

      {/* Testimonials */}
      <section className="container mx-auto px-4">
        <h2 className="text-3xl font-bold text-center mb-10">Parent Reviews</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <div className="flex text-yellow-400 mb-4">★★★★★</div>
            <p className="text-gray-700 italic mb-4">"Absolutely brilliant! My kids get bored of toys so quickly. This library saves us money and space."</p>
            <p className="font-semibold">- Sarah T.</p>
          </div>
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <div className="flex text-yellow-400 mb-4">★★★★★</div>
            <p className="text-gray-700 italic mb-4">"The quality and cleanliness of the toys are top-notch. Love the 15-day swap policy."</p>
            <p className="font-semibold">- Mike R.</p>
          </div>
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <div className="flex text-yellow-400 mb-4">★★★★★</div>
            <p className="text-gray-700 italic mb-4">"The pause feature is a lifesaver when we go on holidays. Great customer service!"</p>
            <p className="font-semibold">- Emily W.</p>
          </div>
        </div>
      </section>
    </div>
  );
}
