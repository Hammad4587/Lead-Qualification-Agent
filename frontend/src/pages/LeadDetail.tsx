import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Building2, Users, Target, Mail } from 'lucide-react';
import { api } from '../services/api';
import type { LeadDetail as LeadDetailType } from '../types';
import LeadScore from '../components/LeadScore';

export default function LeadDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [lead, setLead] = useState<LeadDetailType | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadLead = async () => {
      if (!id) return;

      setLoading(true);
      try {
        const data = await api.getLead(parseInt(id));
        setLead(data);
      } catch (error) {
        console.error('Failed to load lead:', error);
      } finally {
        setLoading(false);
      }
    };

    loadLead();
  }, [id]);

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!lead) {
    return (
      <div className="min-h-screen bg-gray-50 py-8 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <p className="text-gray-500">Lead not found</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <button
          onClick={() => navigate('/dashboard')}
          className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-6"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Dashboard
        </button>

        {/* Lead Overview */}
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <div className="flex justify-between items-start">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{lead.company_name}</h1>
              {lead.domain && (
                <p className="text-gray-500 mt-1">{lead.domain}</p>
              )}
            </div>
            <LeadScore score={lead.overall_score} size="lg" />
          </div>
        </div>

        {/* Company Data */}
        {lead.company_data && (
          <div className="bg-white rounded-lg shadow p-6 mb-6">
            <div className="flex items-center gap-2 mb-4">
              <Building2 className="h-5 w-5 text-blue-600" />
              <h2 className="text-xl font-semibold">Company Information</h2>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm font-medium text-gray-500">Industry</p>
                <p className="mt-1 text-gray-900">{lead.industry || '-'}</p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">Headcount</p>
                <p className="mt-1 text-gray-900">{lead.company_data.headcount?.toLocaleString() || '-'}</p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">Funding Stage</p>
                <p className="mt-1 text-gray-900">{lead.company_data.funding_stage || '-'}</p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">Funding Amount</p>
                <p className="mt-1 text-gray-900">
                  {lead.company_data.funding_amount ? `$${(lead.company_data.funding_amount / 1000000).toFixed(1)}M` : '-'}
                </p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">Location</p>
                <p className="mt-1 text-gray-900">{lead.company_data.location || '-'}</p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">Founded</p>
                <p className="mt-1 text-gray-900">{lead.company_data.founded_year || '-'}</p>
              </div>
            </div>
            {lead.company_data.tech_stack && lead.company_data.tech_stack.length > 0 && (
              <div className="mt-4">
                <p className="text-sm font-medium text-gray-500 mb-2">Tech Stack</p>
                <div className="flex flex-wrap gap-2">
                  {lead.company_data.tech_stack.map((tech, idx) => (
                    <span key={idx} className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm">
                      {tech}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Personnel */}
        {lead.personnel && lead.personnel.length > 0 && (
          <div className="bg-white rounded-lg shadow p-6 mb-6">
            <div className="flex items-center gap-2 mb-4">
              <Users className="h-5 w-5 text-blue-600" />
              <h2 className="text-xl font-semibold">Decision Makers</h2>
            </div>
            <div className="space-y-3">
              {lead.personnel.map((person) => (
                <div key={person.id} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                  <div>
                    <p className="font-medium text-gray-900">{person.name}</p>
                    <p className="text-sm text-gray-600">{person.title}</p>
                    <p className="text-xs text-gray-500">{person.department}</p>
                  </div>
                  {person.recent_job_change && (
                    <span className="px-2 py-1 bg-green-100 text-green-800 text-xs font-medium rounded">
                      New Role
                    </span>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Scoring */}
        {lead.scoring && (
          <div className="bg-white rounded-lg shadow p-6 mb-6">
            <div className="flex items-center gap-2 mb-4">
              <Target className="h-5 w-5 text-blue-600" />
              <h2 className="text-xl font-semibold">Lead Scoring</h2>
            </div>
            <div className="grid grid-cols-3 gap-4 mb-4">
              <div className="text-center">
                <p className="text-sm font-medium text-gray-500">Company Fit</p>
                <p className="mt-1 text-2xl font-bold text-blue-600">{lead.scoring.company_fit_score || '-'}</p>
              </div>
              <div className="text-center">
                <p className="text-sm font-medium text-gray-500">Buying Signals</p>
                <p className="mt-1 text-2xl font-bold text-green-600">{lead.scoring.buying_signal_score || '-'}</p>
              </div>
              <div className="text-center">
                <p className="text-sm font-medium text-gray-500">Personnel</p>
                <p className="mt-1 text-2xl font-bold text-purple-600">{lead.scoring.personnel_score || '-'}</p>
              </div>
            </div>
            {lead.scoring.reasoning && (
              <div className="mt-4 p-4 bg-gray-50 rounded-lg">
                <p className="text-sm font-medium text-gray-700 mb-2">AI Reasoning</p>
                <p className="text-sm text-gray-600">{lead.scoring.reasoning}</p>
              </div>
            )}
          </div>
        )}

        {/* Outreach Template */}
        {lead.outreach && (
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center gap-2 mb-4">
              <Mail className="h-5 w-5 text-blue-600" />
              <h2 className="text-xl font-semibold">Outreach Template</h2>
            </div>
            <div className="space-y-4">
              <div>
                <p className="text-sm font-medium text-gray-500">Subject Line</p>
                <p className="mt-1 text-gray-900">{lead.outreach.subject_line || '-'}</p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">Email Body</p>
                <div className="mt-1 p-4 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-700 whitespace-pre-wrap">{lead.outreach.email_body || '-'}</p>
                </div>
              </div>
              {lead.outreach.talking_points && lead.outreach.talking_points.length > 0 && (
                <div>
                  <p className="text-sm font-medium text-gray-500 mb-2">Talking Points</p>
                  <ul className="list-disc list-inside space-y-1">
                    {lead.outreach.talking_points.map((point, idx) => (
                      <li key={idx} className="text-sm text-gray-700">{point}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
