import React, { useEffect, useState, useRef } from 'react';
import { useParams } from 'react-router-dom';
import api, { getErrorMessage } from '../api/axios';
import { cn } from '../lib/utils';
import { MessageSquare, Calendar, FolderOpen, Activity, X, AlertCircle, RefreshCw } from 'lucide-react';

export default function ProjectDetail() {
  const { id } = useParams();
  const [project, setProject] = useState(null);
  const [activeTab, setActiveTab] = useState('overview');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Sub-data states
  const [feed, setFeed] = useState([]);
  const [meetings, setMeetings] = useState([]);
  const [files, setFiles] = useState([]);

  // Form states
  const [postContent, setPostContent] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Modal states
  const [showMeetingModal, setShowMeetingModal] = useState(false);
  const [meetingForm, setMeetingForm] = useState({ title: '', date: '', content: '' });

  // File upload
  const fileInputRef = useRef(null);

  async function fetchProjectData() {
    setLoading(true);
    setError(null);
    try {
      const [projRes, feedRes, meetRes, fileRes] = await Promise.all([
        api.get(`/projects/${id}`),
        api.get(`/feed/project/${id}`),
        api.get(`/meetings/project/${id}`),
        api.get(`/files/project/${id}`)
      ]);

      setProject(projRes.data);
      setFeed(feedRes.data);
      setMeetings(meetRes.data);
      setFiles(fileRes.data);
    } catch (error) {
      setError(getErrorMessage(error));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchProjectData();
  }, [id]);

  // Notification state for user feedback
  const [notification, setNotification] = useState(null);

  function showNotification(type, message) {
    setNotification({ type, message });
    setTimeout(() => setNotification(null), 5000);
  }

  // Handle post submission
  async function handlePostSubmit(e) {
    e.preventDefault();
    if (!postContent.trim() || isSubmitting) return;

    setIsSubmitting(true);
    try {
      const response = await api.post('/feed/posts', {
        content: postContent,
        project_id: parseInt(id)
      });
      setFeed([response.data, ...feed]);
      setPostContent('');
      showNotification('success', 'Post created successfully!');
    } catch (error) {
      showNotification('error', getErrorMessage(error));
    } finally {
      setIsSubmitting(false);
    }
  }

  // Handle meeting creation
  async function handleMeetingSubmit(e) {
    e.preventDefault();
    if (!meetingForm.title.trim() || !meetingForm.date || isSubmitting) return;

    setIsSubmitting(true);
    try {
      const response = await api.post('/meetings/', {
        title: meetingForm.title,
        date: new Date(meetingForm.date).toISOString(),
        content: meetingForm.content,
        project_id: parseInt(id)
      });
      setMeetings([response.data, ...meetings]);
      setMeetingForm({ title: '', date: '', content: '' });
      setShowMeetingModal(false);
      showNotification('success', 'Meeting scheduled successfully!');
    } catch (error) {
      showNotification('error', getErrorMessage(error));
    } finally {
      setIsSubmitting(false);
    }
  }

  // Handle file upload
  async function handleFileUpload(e) {
    const file = e.target.files?.[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setIsSubmitting(true);
    try {
      const response = await api.post(`/files/upload?project_id=${id}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setFiles([response.data, ...files]);
      showNotification('success', 'File uploaded successfully!');
    } catch (error) {
      showNotification('error', getErrorMessage(error));
    } finally {
      setIsSubmitting(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <RefreshCw className="h-8 w-8 text-indigo-600 animate-spin" />
        <span className="ml-3 text-gray-600">Loading project...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
        <AlertCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-red-800 mb-2">Error Loading Project</h3>
        <p className="text-red-600 mb-4">{error}</p>
        <button
          onClick={fetchProjectData}
          className="inline-flex items-center px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700"
        >
          <RefreshCw className="h-4 w-4 mr-2" />
          Try Again
        </button>
      </div>
    );
  }

  if (!project) return <div className="p-8">Project not found</div>;

  const tabs = [
    { id: 'overview', label: 'Overview', icon: Activity },
    { id: 'feed', label: 'Feed', icon: MessageSquare },
    { id: 'meetings', label: 'Meetings', icon: Calendar },
    { id: 'files', label: 'Files', icon: FolderOpen },
  ];

  return (
    <div className="space-y-6">
      {/* Notification Toast */}
      {notification && (
        <div className={cn(
          "fixed top-4 right-4 z-50 p-4 rounded-lg shadow-lg flex items-center space-x-3 max-w-md",
          notification.type === 'success' ? "bg-green-50 border border-green-200" : "bg-red-50 border border-red-200"
        )}>
          {notification.type === 'success' ? (
            <div className="h-5 w-5 text-green-500">✓</div>
          ) : (
            <AlertCircle className="h-5 w-5 text-red-500" />
          )}
          <p className={notification.type === 'success' ? "text-green-800" : "text-red-800"}>
            {notification.message}
          </p>
          <button onClick={() => setNotification(null)} className="ml-auto">
            <X className="h-4 w-4 text-gray-500" />
          </button>
        </div>
      )}

      {/* Header */}
      <div className="bg-white shadow rounded-lg p-6">
        <h1 className="text-3xl font-bold text-gray-900">{project.name}</h1>
        <div className="mt-2 flex items-center text-sm text-gray-500 space-x-4">
            <span className={cn("px-2 py-1 rounded-full text-xs font-semibold",
                project.traffic_light === 'GREEN' ? "bg-green-100 text-green-800" :
                project.traffic_light === 'YELLOW' ? "bg-yellow-100 text-yellow-800" : "bg-red-100 text-red-800"
            )}>
                {project.traffic_light}
            </span>
            <span>{project.phase}</span>
            <span>Status: {project.status}</span>
        </div>
        <p className="mt-4 text-gray-700">{project.description}</p>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
            {tabs.map((tab) => {
                const Icon = tab.icon;
                return (
                    <button
                        key={tab.id}
                        onClick={() => setActiveTab(tab.id)}
                        className={cn(
                            "group inline-flex items-center py-4 px-1 border-b-2 font-medium text-sm",
                            activeTab === tab.id
                            ? "border-indigo-500 text-indigo-600"
                            : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
                        )}
                    >
                        <Icon className={cn("mr-2 h-5 w-5", activeTab === tab.id ? "text-indigo-500" : "text-gray-400 group-hover:text-gray-500")} />
                        {tab.label}
                    </button>
                )
            })}
        </nav>
      </div>

      {/* Content Area */}
      <div className="bg-white shadow rounded-lg p-6 min-h-[400px]">
        {activeTab === 'overview' && (
            <div>
                <h3 className="text-lg font-medium text-gray-900">Project Overview</h3>
                <div className="mt-4 grid grid-cols-3 gap-4">
                    <div className="bg-gray-50 p-4 rounded-md text-center">
                        <span className="block text-2xl font-bold text-gray-900">{meetings.length}</span>
                        <span className="text-sm text-gray-500">Meetings</span>
                    </div>
                    <div className="bg-gray-50 p-4 rounded-md text-center">
                        <span className="block text-2xl font-bold text-gray-900">{files.length}</span>
                        <span className="text-sm text-gray-500">Files</span>
                    </div>
                    <div className="bg-gray-50 p-4 rounded-md text-center">
                        <span className="block text-2xl font-bold text-gray-900">{feed.length}</span>
                        <span className="text-sm text-gray-500">Posts</span>
                    </div>
                </div>
            </div>
        )}

        {activeTab === 'feed' && (
            <div className="space-y-4">
                <form onSubmit={handlePostSubmit} className="flex space-x-3">
                    <input
                        type="text"
                        className="flex-1 border rounded-md px-4 py-2"
                        placeholder="Share an update..."
                        value={postContent}
                        onChange={(e) => setPostContent(e.target.value)}
                        maxLength={2000}
                    />
                    <button
                        type="submit"
                        disabled={isSubmitting || !postContent.trim()}
                        className={cn(
                            "px-4 py-2 rounded-md text-white",
                            isSubmitting || !postContent.trim()
                                ? "bg-indigo-400 cursor-not-allowed"
                                : "bg-indigo-600 hover:bg-indigo-700"
                        )}
                    >
                        {isSubmitting ? 'Posting...' : 'Post'}
                    </button>
                </form>
                <div className="space-y-4">
                    {feed.length === 0 ? <p className="text-gray-500">No posts yet.</p> : feed.map(post => (
                        <div key={post.id} className="border-b pb-4">
                            <p className="text-gray-900">{post.content}</p>
                            <span className="text-xs text-gray-500">{new Date(post.created_at).toLocaleString()}</span>
                        </div>
                    ))}
                </div>
            </div>
        )}

        {activeTab === 'meetings' && (
            <div className="space-y-4">
                 <div className="flex justify-between">
                    <h3 className="text-lg font-medium">Meetings</h3>
                    <button
                        onClick={() => setShowMeetingModal(true)}
                        className="text-sm text-indigo-600 hover:text-indigo-900"
                    >
                        + Schedule Meeting
                    </button>
                </div>
                {meetings.length === 0 ? <p className="text-gray-500">No meetings recorded.</p> : meetings.map(meeting => (
                    <div key={meeting.id} className="border p-4 rounded-md">
                        <div className="flex justify-between">
                            <h4 className="font-bold">{meeting.title}</h4>
                            <span className="text-sm text-gray-500">{new Date(meeting.date).toLocaleDateString()}</span>
                        </div>
                        <p className="text-gray-600 mt-1">{meeting.content || "No minutes yet."}</p>
                    </div>
                ))}
            </div>
        )}

        {activeTab === 'files' && (
            <div className="space-y-4">
                <div className="flex justify-between">
                    <h3 className="text-lg font-medium">Files</h3>
                    <button
                        onClick={() => fileInputRef.current?.click()}
                        disabled={isSubmitting}
                        className="text-sm text-indigo-600 hover:text-indigo-900"
                    >
                        {isSubmitting ? 'Uploading...' : '+ Upload File'}
                    </button>
                    <input
                        ref={fileInputRef}
                        type="file"
                        className="hidden"
                        onChange={handleFileUpload}
                        accept=".pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.txt,.csv,.png,.jpg,.jpeg,.gif"
                    />
                </div>
                {files.length === 0 ? <p className="text-gray-500">No files uploaded.</p> : files.map(file => (
                    <div key={file.id} className="flex items-center justify-between border p-3 rounded-md">
                        <div className="flex items-center">
                            <FolderOpen className="h-5 w-5 text-gray-400 mr-3" />
                            <span>{file.filename}</span>
                        </div>
                        <span className="text-xs text-gray-500">{new Date(file.uploaded_at).toLocaleDateString()}</span>
                    </div>
                ))}
            </div>
        )}
      </div>

      {/* Meeting Modal */}
      {showMeetingModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-lg font-medium">Schedule Meeting</h3>
              <button onClick={() => setShowMeetingModal(false)}>
                <X className="h-5 w-5 text-gray-500" />
              </button>
            </div>
            <form onSubmit={handleMeetingSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">Title</label>
                <input
                  type="text"
                  required
                  maxLength={200}
                  className="mt-1 w-full border rounded-md px-3 py-2"
                  value={meetingForm.title}
                  onChange={(e) => setMeetingForm({...meetingForm, title: e.target.value})}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Date & Time</label>
                <input
                  type="datetime-local"
                  required
                  className="mt-1 w-full border rounded-md px-3 py-2"
                  value={meetingForm.date}
                  onChange={(e) => setMeetingForm({...meetingForm, date: e.target.value})}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Notes (optional)</label>
                <textarea
                  className="mt-1 w-full border rounded-md px-3 py-2"
                  rows={3}
                  maxLength={5000}
                  value={meetingForm.content}
                  onChange={(e) => setMeetingForm({...meetingForm, content: e.target.value})}
                />
              </div>
              <div className="flex justify-end space-x-3">
                <button
                  type="button"
                  onClick={() => setShowMeetingModal(false)}
                  className="px-4 py-2 border rounded-md text-gray-700 hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className={cn(
                    "px-4 py-2 rounded-md text-white",
                    isSubmitting ? "bg-indigo-400" : "bg-indigo-600 hover:bg-indigo-700"
                  )}
                >
                  {isSubmitting ? 'Scheduling...' : 'Schedule'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
