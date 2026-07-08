import Link from 'next/link';

export default function Navbar() {
  return (
    <nav className="bg-white shadow-md p-4">
      <div className="container mx-auto flex justify-between items-center">
        <Link href="/" className="text-2xl font-bold text-blue-600">
          PlayLib
        </Link>
        <div className="space-x-6">
          <Link href="/catalog" className="text-gray-700 hover:text-blue-600">
            Catalog
          </Link>
          <Link href="/subscribe" className="text-gray-700 hover:text-blue-600">
            Subscription
          </Link>
          <Link href="/dashboard" className="text-gray-700 hover:text-blue-600">
            Dashboard
          </Link>
          <Link href="/admin" className="text-gray-700 hover:text-blue-600">
            Admin
          </Link>
          <Link href="/subscribe" className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition">
            Subscribe Now
          </Link>
        </div>
      </div>
    </nav>
  );
}
