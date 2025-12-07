import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, Plus } from 'lucide-react';
import { api } from '../services/api';

export default function UploadLeads() {
  const navigate = useNavigate();
  const [uploading, setUploading] = useState(false);
  const [csvFile, setCsvFile] = useState<File | null>(null);
  const [manualData, setManualData] = useState({
    companyName: '',
    domain: '',
    industry: ''
  });

  const handleCSVUpload = async () => {
    if (!csvFile) return;

    setUploading(true);
    try {
      const result = await api.uploadCSV(csvFile, true);
      alert(`Successfully uploaded ${result.total_leads} leads! Enrichment job ${result.job_id} started.`);
      navigate('/dashboard');
    } catch (error) {
      console.error('Upload failed:', error);
      alert('Failed to upload CSV. Please check the file format.');
    } finally {
      setUploading(false);
    }
  };

  const handleManualCreate = async () => {
    if (!manualData.companyName) {
      alert('Company name is required');
      return;
    }

    setUploading(true);
    try {
      await api.createLead(
        manualData.companyName,
        manualData.domain || undefined,
        manualData.industry || undefined,
        true
      );
      alert(`Lead "${manualData.companyName}" created and enrichment started!`);
      setManualData({ companyName: '', domain: '', industry: '' });
      navigate('/dashboard');
    } catch (error) {
      console.error('Create failed:', error);
      alert('Failed to create lead.');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-3xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Upload Leads</h1>

        {/* CSV Upload Section */}
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <div className="flex items-center gap-2 mb-4">
            <Upload className="h-5 w-5 text-blue-600" />
            <h2 className="text-xl font-semibold">CSV Upload</h2>
          </div>
          <p className="text-sm text-gray-600 mb-4">
            Upload a CSV file with company information. Required column: <code className="bg-gray-100 px-1 py-0.5 rounded">company_name</code>.
            Optional: <code className="bg-gray-100 px-1 py-0.5 rounded">domain</code>, <code className="bg-gray-100 px-1 py-0.5 rounded">industry</code>
          </p>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Choose CSV File
              </label>
              <input
                type="file"
                accept=".csv"
                onChange={(e) => setCsvFile(e.target.files?.[0] || null)}
                className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
              />
            </div>

            {csvFile && (
              <div className="p-3 bg-blue-50 rounded-md">
                <p className="text-sm text-blue-800">
                  <strong>Selected:</strong> {csvFile.name} ({(csvFile.size / 1024).toFixed(2)} KB)
                </p>
              </div>
            )}

            <button
              onClick={handleCSVUpload}
              disabled={!csvFile || uploading}
              className="w-full flex justify-center items-center gap-2 py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:bg-gray-400 disabled:cursor-not-allowed"
            >
              {uploading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  Uploading...
                </>
              ) : (
                <>
                  <Upload className="h-4 w-4" />
                  Upload and Start Enrichment
                </>
              )}
            </button>
          </div>
        </div>

        {/* Manual Entry Section */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center gap-2 mb-4">
            <Plus className="h-5 w-5 text-blue-600" />
            <h2 className="text-xl font-semibold">Manual Entry</h2>
          </div>
          <p className="text-sm text-gray-600 mb-4">
            Add a single lead manually
          </p>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Company Name *
              </label>
              <input
                type="text"
                value={manualData.companyName}
                onChange={(e) => setManualData({...manualData, companyName: e.target.value})}
                placeholder="Acme Corp"
                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-blue-500 focus:border-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Domain
              </label>
              <input
                type="text"
                value={manualData.domain}
                onChange={(e) => setManualData({...manualData, domain: e.target.value})}
                placeholder="acme.com"
                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-blue-500 focus:border-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Industry
              </label>
              <select
                value={manualData.industry}
                onChange={(e) => setManualData({...manualData, industry: e.target.value})}
                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="">Select Industry</option>
                <option value="SaaS">SaaS</option>
                <option value="FinTech">FinTech</option>
                <option value="E-commerce">E-commerce</option>
                <option value="Healthcare">Healthcare</option>
                <option value="Manufacturing">Manufacturing</option>
              </select>
            </div>

            <button
              onClick={handleManualCreate}
              disabled={!manualData.companyName || uploading}
              className="w-full flex justify-center items-center gap-2 py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500 disabled:bg-gray-400 disabled:cursor-not-allowed"
            >
              {uploading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  Creating...
                </>
              ) : (
                <>
                  <Plus className="h-4 w-4" />
                  Create Lead and Start Enrichment
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
