import React, { useState } from 'react';
import axios from 'axios';
import { Upload, FileText, Users, Calendar, Star, Briefcase, Search } from 'lucide-react';

const Dashboard = () => {
  const [jobDesc, setJobDesc] = useState('');
  const [resumes, setResumes] = useState([]);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    const formData = new FormData();
    formData.append('job_desc', jobDesc);
    resumes.forEach((file) => formData.append('resumes', file));

    try {
      const res = await axios.post('/api/talent/run-agent/', formData, {
        headers: {
          Authorization: `Bearer ${localStorage.getItem('access')}`,
          'Content-Type': 'multipart/form-data',
        },
      });
      setResult(res.data);
    } catch (err) {
      alert('Error running agent');
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 90) return 'text-green-600 bg-green-50';
    if (score >= 80) return 'text-blue-600 bg-blue-50';
    if (score >= 70) return 'text-yellow-600 bg-yellow-50';
    return 'text-red-600 bg-red-50';
  };

  const getScoreIcon = (score) => {
    if (score >= 90) return '🌟';
    if (score >= 80) return '⭐';
    if (score >= 70) return '✨';
    return '📋';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100 p-4">
      <div className="max-w-6xl mx-auto">
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-2">
            <div className="p-2 bg-indigo-600 rounded-lg">
              <Briefcase className="w-6 h-6 text-white" />
            </div>
            <h1 className="text-3xl font-bold text-slate-800">Talent Acquisition Dashboard</h1>
          </div>
          <p className="text-slate-600">AI-powered candidate screening and interview scheduling</p>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div className="bg-white rounded-2xl shadow-xl border border-slate-200 overflow-hidden">
            <div className="bg-gradient-to-r from-indigo-600 to-purple-600 px-6 py-4">
              <div className="flex items-center gap-2 text-white">
                <Search className="w-5 h-5" />
                <h2 className="text-xl font-semibold">Job Requirements</h2>
              </div>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="p-6 space-y-6">
                <div>
                  <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-3">
                    <FileText className="w-4 h-4 text-indigo-600" />
                    Job Description
                  </label>
                  <textarea
                    value={jobDesc}
                    onChange={(e) => setJobDesc(e.target.value)}
                    placeholder="Enter the job description, requirements, and qualifications..."
                    className="w-full h-32 px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-all duration-200 resize-none text-sm"
                    required
                  />
                </div>
                <div>
                  <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-3">
                    <Upload className="w-4 h-4 text-indigo-600" />
                    Upload Resumes
                  </label>
                  <div className="relative">
                    <input
                      type="file"
                      multiple
                      accept=".pdf,.doc,.docx"
                      onChange={(e) => setResumes(Array.from(e.target.files))}
                      className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-all duration-200 text-sm file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:bg-indigo-50 file:text-indigo-600 hover:file:bg-indigo-100"
                      required
                    />
                  </div>
                  {resumes.length > 0 && (
                    <p className="text-xs text-slate-500 mt-2">
                      {resumes.length} file{resumes.length !== 1 ? 's' : ''} selected
                    </p>
                  )}
                </div>
                <button
                  type="submit"
                  disabled={loading || !jobDesc.trim() || resumes.length === 0}
                  className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 text-white py-3 px-6 rounded-lg font-semibold hover:from-indigo-700 hover:to-purple-700 focus:ring-4 focus:ring-indigo-200 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                >
                  {loading ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      Processing...
                    </>
                  ) : (
                    <>
                      <Search className="w-4 h-4" />
                      Run AI Agent
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
          {result && (
            <div className="space-y-6">
              <div className="bg-white rounded-2xl shadow-xl border border-slate-200 overflow-hidden">
                <div className="bg-gradient-to-r from-emerald-600 to-teal-600 px-6 py-4">
                  <div className="flex items-center gap-2 text-white">
                    <Users className="w-5 h-5" />
                    <h3 className="text-xl font-semibold">Top Candidates</h3>
                  </div>
                </div>

                <div className="p-6">
                  <div className="space-y-3">
                    {result.ranked.map((candidate, index) => (
                      <div
                        key={index}
                        className="flex items-center justify-between p-4 bg-slate-50 rounded-lg border border-slate-200 hover:shadow-md transition-all duration-200"
                      >
                        <div className="flex items-center gap-4">
                          <div className="flex items-center justify-center w-10 h-10 bg-indigo-600 text-white rounded-full font-semibold text-sm">
                            {index + 1}
                          </div>
                          <div>
                            <p className="font-semibold text-slate-800">{candidate.candidate.name}</p>
                            <p className="text-xs text-slate-500">Candidate #{index + 1}</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className="text-lg">{getScoreIcon(candidate.score)}</span>
                          <span
                            className={`px-3 py-1 rounded-full text-sm font-semibold ${getScoreColor(candidate.score)}`}
                          >
                            {candidate.score}%
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
              <div className="bg-white rounded-2xl shadow-xl border border-slate-200 overflow-hidden">
                <div className="bg-gradient-to-r from-orange-600 to-pink-600 px-6 py-4">
                  <div className="flex items-center gap-2 text-white">
                    <Calendar className="w-5 h-5" />
                    <h3 className="text-xl font-semibold">Interview Schedule</h3>
                  </div>
                </div>

                <div className="p-6">
                  <div className="space-y-3">
                    {result.schedule.map((scheduleItem, index) => (
                      <div
                        key={index}
                        className="flex items-start gap-4 p-4 bg-slate-50 rounded-lg border border-slate-200 hover:shadow-md transition-all duration-200"
                      >
                        <div className="flex items-center justify-center w-8 h-8 bg-orange-100 text-orange-600 rounded-full text-sm font-semibold mt-0.5">
                          {index + 1}
                        </div>
                        <div className="flex-1">
                          <p className="text-slate-800 font-medium">{scheduleItem}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}
          {!result && !loading && (
            <div className="bg-white rounded-2xl shadow-xl border border-slate-200 overflow-hidden">
              <div className="p-12 text-center">
                <div className="w-16 h-16 bg-slate-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Users className="w-8 h-8 text-slate-400" />
                </div>
                <h3 className="text-lg font-semibold text-slate-800 mb-2">Ready to Find Top Talent</h3>
                <p className="text-slate-500 text-sm">
                  Upload resumes and job description to get AI-powered candidate rankings and interview scheduling.
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
