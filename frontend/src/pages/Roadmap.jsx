import React, { useState } from 'react';
import axios from 'axios';
import { Calendar, Users, Link, FileText, Target, Plus, Edit3, AlertCircle } from 'lucide-react';

const Roadmap = () => {
  const [feedback, setFeedback] = useState('');
  const [featureRequests, setFeatureRequests] = useState('');
  const [teamCapacity, setTeamCapacity] = useState('');
  const [competitorUrls, setCompetitorUrls] = useState('');
  const [jiraProject, setJiraProject] = useState('');
  const [roadmapId, setRoadmapId] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    const data = {
      feedback: feedback.split('\n').filter(Boolean),
      feature_requests: featureRequests.split('\n').filter(Boolean),
      team_capacity: teamCapacity || 'Default capacity',
      competitor_urls: competitorUrls.split('\n').filter(Boolean),
      jira_project: jiraProject || 'DEFAULT_PROJECT',
      roadmap_id: roadmapId || undefined,
    };

    try {
      const res = await axios.post('/api/roadmap/run-agent/', data, {
        headers: { Authorization: `Bearer ${localStorage.getItem('access')}` },
      });
      setResult(res.data.roadmap || {});
      if (res.data.roadmap_id) {
        setRoadmapId(res.data.roadmap_id);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Error running roadmap agent');
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 90) return 'bg-green-100 text-green-800 border-green-200';
    if (score >= 80) return 'bg-blue-100 text-blue-800 border-blue-200';
    if (score >= 70) return 'bg-yellow-100 text-yellow-800 border-yellow-200';
    return 'bg-gray-100 text-gray-800 border-gray-200';
  };

  const columnColors = {
    'Backlog': 'bg-gray-50 border-gray-200',
    'Month 1': 'bg-blue-50 border-blue-200',
    'Month 2': 'bg-purple-50 border-purple-200',
    'Month 3': 'bg-green-50 border-green-200'
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50 p-4">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-8">
          <div className="flex items-center justify-center mb-4">
            <Target className="w-8 h-8 text-blue-600 mr-3" />
            <h1 className="text-4xl font-bold text-gray-900">Roadmap Planner</h1>
          </div>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Transform user feedback and feature requests into a strategic product roadmap
          </p>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border-l-4 border-red-400 rounded-r-lg">
            <div className="flex items-center">
              <AlertCircle className="w-5 h-5 text-red-400 mr-2" />
              <p className="text-red-700">{error}</p>
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 xl:grid-cols-2 gap-8">
          <div className="bg-white rounded-2xl shadow-xl p-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-6 flex items-center">
              <Edit3 className="w-6 h-6 mr-2 text-blue-600" />
              Configuration
            </h2>

            <form onSubmit={handleSubmit} className="space-y-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Roadmap ID (Optional for updates)
                </label>
                <input
                  type="text"
                  value={roadmapId}
                  onChange={(e) => setRoadmapId(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                  placeholder="Enter existing roadmap ID"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
                  <FileText className="w-4 h-4 mr-1" />
                  User Feedback
                </label>
                <textarea
                  value={feedback}
                  onChange={(e) => setFeedback(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all resize-none"
                  placeholder="Enter user feedback (one per line)"
                  rows={4}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
                  <Plus className="w-4 h-4 mr-1" />
                  Feature Requests
                </label>
                <textarea
                  value={featureRequests}
                  onChange={(e) => setFeatureRequests(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all resize-none"
                  placeholder="Enter feature requests (one per line)"
                  rows={4}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
                  <Users className="w-4 h-4 mr-1" />
                  Team Capacity
                </label>
                <input
                  type="text"
                  value={teamCapacity}
                  onChange={(e) => setTeamCapacity(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                  placeholder="e.g., 5 engineers"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
                  <Link className="w-4 h-4 mr-1" />
                  Competitor URLs
                </label>
                <textarea
                  value={competitorUrls}
                  onChange={(e) => setCompetitorUrls(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all resize-none"
                  placeholder="Enter competitor URLs (one per line)"
                  rows={3}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Jira Project Key
                </label>
                <input
                  type="text"
                  value={jiraProject}
                  onChange={(e) => setJiraProject(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                  placeholder="e.g., PROJ"
                />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full bg-gradient-to-r from-blue-600 to-purple-600 text-white py-4 px-6 rounded-lg font-semibold hover:from-blue-700 hover:to-purple-700 focus:ring-4 focus:ring-blue-200 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
              >
                {loading ? (
                  <>
                    <div className="animate-spin rounded-full h-5 w-5 border-2 border-white border-t-transparent mr-2"></div>
                    Processing...
                  </>
                ) : (
                  <>
                    <Calendar className="w-5 h-5 mr-2" />
                    {roadmapId ? 'Update Roadmap' : 'Generate Roadmap'}
                  </>
                )}
              </button>
            </form>
          </div>

          {result && (
            <div className="bg-white rounded-2xl shadow-xl p-8">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-2xl font-semibold text-gray-900 flex items-center">
                  <Target className="w-6 h-6 mr-2 text-green-600" />
                  Product Roadmap
                </h3>
                <div className="text-sm text-gray-500 bg-gray-100 px-3 py-1 rounded-full">
                  ID: {roadmapId}
                </div>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
                {['Backlog', 'Month 1', 'Month 2', 'Month 3'].map((column) => (
                  <div key={column} className={`rounded-xl border-2 ${columnColors[column]} p-4`}>
                    <h4 className="font-semibold text-gray-800 mb-4 text-center pb-2 border-b border-gray-200">
                      {column}
                    </h4>
                    <div className="space-y-3">
                      {(result[column] || []).map((feature, index) => (
                        <div
                          key={index}
                          className="bg-white rounded-lg p-4 shadow-sm border border-gray-100 hover:shadow-md transition-shadow"
                        >
                          <h5 className="font-medium text-gray-800 mb-2 leading-tight">
                            {feature.name}
                          </h5>
                          <div className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium border ${getScoreColor(feature.score)}`}>
                            Score: {feature.score}
                          </div>
                        </div>
                      ))}
                      {(!result[column] || result[column].length === 0) && (
                        <div className="text-center text-gray-400 py-8">
                          <div className="w-12 h-12 mx-auto mb-2 opacity-20">
                            <Plus className="w-full h-full" />
                          </div>
                          <p className="text-sm">No items yet</p>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {!result && !loading && (
            <div className="text-center mt-12">
              <div className="w-24 h-24 mx-auto mb-4 text-gray-300">
                <Calendar className="w-full h-full" />
              </div>
              <h3 className="text-xl font-medium text-gray-500 mb-2">Ready to Plan</h3>
              <p className="text-gray-400">Fill out the form above to generate your product roadmap</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Roadmap;
