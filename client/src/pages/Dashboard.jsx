import React, { useEffect, useState } from 'react';
import api from '../api/axios';
import { cn } from '../lib/utils';
import { Link } from 'react-router-dom';
import { AlertCircle, RefreshCw } from 'lucide-react';

export default function Dashboard() {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  async function fetchProjects() {
    setLoading(true);
    setError(null);
    try {
      const response = await api.get('/projects');
      setProjects(response.data);
    } catch (error) {
      console.error("Failed to fetch projects", error);
      if (error.response?.status === 401) {
        setError("Please log in to view projects.");
      } else if (error.response?.status === 429) {
        setError("Too many requests. Please wait a moment and try again.");
      } else if (error.code === 'ERR_NETWORK') {
        setError("Unable to connect to server. Please check your connection.");
      } else {
        setError(error.response?.data?.detail || "Failed to load projects. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchProjects();
  }, []);

  const getTrafficLightColor = (status) => {
    switch (status) {
      case 'GREEN': return 'bg-green-500';
      case 'YELLOW': return 'bg-yellow-500';
      case 'RED': return 'bg-red-500';
      default: return 'bg-gray-300';
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <RefreshCw className="h-8 w-8 text-indigo-600 animate-spin" />
        <span className="ml-3 text-gray-600">Loading projects...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
        <AlertCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-red-800 mb-2">Error Loading Projects</h3>
        <p className="text-red-600 mb-4">{error}</p>
        <button
          onClick={fetchProjects}
          className="inline-flex items-center px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700"
        >
          <RefreshCw className="h-4 w-4 mr-2" />
          Try Again
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Project Dashboard</h1>
        <button className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 text-sm font-medium shadow-sm">
          + New Project
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {projects.map((project) => (
          <Link 
            key={project.id} 
            to={`/projects/${project.id}`}
            className="block bg-white rounded-lg border border-gray-200 shadow-sm hover:shadow-md transition-shadow p-6"
          >
            <div className="flex items-start justify-between mb-4">
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-gray-900 truncate">{project.name}</h3>
                <p className="text-sm text-gray-500 mt-1">{project.phase}</p>
              </div>
              <div className={cn("w-4 h-4 rounded-full shadow-sm", getTrafficLightColor(project.traffic_light))} />
            </div>
            
            <div className="text-sm text-gray-600 line-clamp-2">
              {project.description || "No description provided."}
            </div>

            <div className="mt-4 pt-4 border-t border-gray-100 flex items-center justify-between text-xs text-gray-500">
              <span>Status: {project.status}</span>
              <span>ID: {project.id}</span>
            </div>
          </Link>
        ))}
        
        {projects.length === 0 && (
          <div className="col-span-full text-center py-12 bg-gray-50 rounded-lg border-2 border-dashed border-gray-300">
            <p className="text-gray-500">No projects found. Create one to get started.</p>
          </div>
        )}
      </div>
    </div>
  );
}
