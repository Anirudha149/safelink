import { ScanForm } from './components/ScanForm';
import { History } from './components/History';
import './App.css';

function App() {
  return (
    <div className="min-h-screen bg-gray-50 py-12 px-4">
      <div className="max-w-3xl mx-auto">
        {/* Header */}
        <header className="text-center mb-10">
          <h1 className="text-4xl font-bold text-gray-900 mb-3">SafeLink</h1>
          <p className="text-xl text-gray-600">
            Personal Digital Safety Assistant
          </p>
          <p className="text-sm text-gray-500 mt-2">
            Check suspicious URLs and messages for phishing &amp; scam indicators
          </p>
        </header>

        {/* Main Content */}
        <main className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 md:p-8">
          <ScanForm />
          <History />
        </main>

        {/* Footer */}
        <footer className="text-center mt-8 text-sm text-gray-400">
          <p>Built as a portfolio project &middot; Not a substitute for professional security tools</p>
        </footer>
      </div>
    </div>
  );
}

export default App;