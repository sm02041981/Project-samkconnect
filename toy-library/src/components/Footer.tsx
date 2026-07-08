import Link from 'next/link';

export default function Footer() {
  return (
    <footer className="bg-gray-100 py-8 mt-12 border-t">
      <div className="container mx-auto px-4 grid grid-cols-1 md:grid-cols-3 gap-8">
        <div>
          <h3 className="text-xl font-bold text-gray-800 mb-4">PlayLib</h3>
          <p className="text-gray-600">
            A subscription-based toy and book library providing clutter-free, affordable, and educational play for your children.
          </p>
        </div>
        <div>
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Quick Links</h3>
          <ul className="space-y-2">
            <li><Link href="/" className="text-gray-600 hover:text-blue-600">Home</Link></li>
            <li><Link href="/catalog" className="text-gray-600 hover:text-blue-600">Catalog</Link></li>
            <li><Link href="/subscribe" className="text-gray-600 hover:text-blue-600">Subscription Plans</Link></li>
          </ul>
        </div>
        <div>
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Support</h3>
          <ul className="space-y-2">
            <li><Link href="#" className="text-gray-600 hover:text-blue-600">About Us</Link></li>
            <li><Link href="#" className="text-gray-600 hover:text-blue-600">Contact</Link></li>
            <li><Link href="#" className="text-gray-600 hover:text-blue-600">Policies</Link></li>
          </ul>
        </div>
      </div>
      <div className="container mx-auto px-4 mt-8 pt-4 border-t text-center text-gray-500">
        &copy; {new Date().getFullYear()} PlayLib. All rights reserved.
      </div>
    </footer>
  );
}
