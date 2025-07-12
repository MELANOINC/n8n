import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Main App Component
function App() {
  const [ideas, setIdeas] = useState([]);
  const [filteredIdeas, setFilteredIdeas] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingIdea, setEditingIdea] = useState(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("");
  const [selectedTag, setSelectedTag] = useState("");
  const [categories, setCategories] = useState([]);
  const [tags, setTags] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showArchived, setShowArchived] = useState(false);

  // Form state
  const [formData, setFormData] = useState({
    title: "",
    content: "",
    category: "General",
    tags: []
  });

  // Fetch ideas from backend
  const fetchIdeas = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API}/ideas?archived=${showArchived}`);
      setIdeas(response.data);
      setFilteredIdeas(response.data);
    } catch (error) {
      console.error("Error fetching ideas:", error);
    } finally {
      setLoading(false);
    }
  };

  // Fetch categories and tags
  const fetchMetadata = async () => {
    try {
      const [categoriesRes, tagsRes] = await Promise.all([
        axios.get(`${API}/categories`),
        axios.get(`${API}/tags`)
      ]);
      setCategories(categoriesRes.data);
      setTags(tagsRes.data);
    } catch (error) {
      console.error("Error fetching metadata:", error);
    }
  };

  // Search functionality
  const handleSearch = async () => {
    if (searchQuery.trim()) {
      try {
        const response = await axios.get(`${API}/ideas/search?q=${encodeURIComponent(searchQuery)}&archived=${showArchived}`);
        setFilteredIdeas(response.data);
      } catch (error) {
        console.error("Error searching ideas:", error);
      }
    } else {
      setFilteredIdeas(ideas);
    }
  };

  // Filter ideas based on category and tag
  const applyFilters = () => {
    let filtered = searchQuery ? filteredIdeas : ideas;

    if (selectedCategory) {
      filtered = filtered.filter(idea => idea.category === selectedCategory);
    }

    if (selectedTag) {
      filtered = filtered.filter(idea => idea.tags.includes(selectedTag));
    }

    setFilteredIdeas(filtered);
  };

  // Submit form (create or update)
  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingIdea) {
        // Update existing idea
        await axios.put(`${API}/ideas/${editingIdea.id}`, formData);
      } else {
        // Create new idea
        await axios.post(`${API}/ideas`, formData);
      }
      
      // Reset form and refresh ideas
      setFormData({ title: "", content: "", category: "General", tags: [] });
      setShowForm(false);
      setEditingIdea(null);
      fetchIdeas();
      fetchMetadata();
    } catch (error) {
      console.error("Error saving idea:", error);
    }
  };

  // Edit idea
  const handleEdit = (idea) => {
    setEditingIdea(idea);
    setFormData({
      title: idea.title,
      content: idea.content,
      category: idea.category,
      tags: idea.tags
    });
    setShowForm(true);
  };

  // Archive/Unarchive idea
  const handleArchive = async (ideaId, isArchived) => {
    try {
      if (isArchived) {
        await axios.post(`${API}/ideas/${ideaId}/unarchive`);
      } else {
        await axios.delete(`${API}/ideas/${ideaId}`);
      }
      fetchIdeas();
      fetchMetadata();
    } catch (error) {
      console.error("Error updating idea:", error);
    }
  };

  // Add tag to form
  const addTag = (newTag) => {
    if (newTag && !formData.tags.includes(newTag)) {
      setFormData(prev => ({
        ...prev,
        tags: [...prev.tags, newTag]
      }));
    }
  };

  // Remove tag from form
  const removeTag = (tagToRemove) => {
    setFormData(prev => ({
      ...prev,
      tags: prev.tags.filter(tag => tag !== tagToRemove)
    }));
  };

  // Effects
  useEffect(() => {
    fetchIdeas();
    fetchMetadata();
  }, [showArchived]);

  useEffect(() => {
    if (searchQuery) {
      const timeoutId = setTimeout(handleSearch, 300);
      return () => clearTimeout(timeoutId);
    } else {
      setFilteredIdeas(ideas);
    }
  }, [searchQuery, ideas]);

  useEffect(() => {
    applyFilters();
  }, [selectedCategory, selectedTag, ideas]);

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <h1 className="text-2xl font-bold text-gray-900">💡 Idea Logger</h1>
            <button
              onClick={() => {
                setShowForm(true);
                setEditingIdea(null);
                setFormData({ title: "", content: "", category: "General", tags: [] });
              }}
              className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors font-medium"
            >
              + New Idea
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex gap-8">
          {/* Sidebar */}
          <aside className="w-64 flex-shrink-0">
            {/* Search */}
            <div className="bg-white rounded-lg shadow-sm p-4 mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">Search Ideas</label>
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search by title or content..."
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            {/* Filters */}
            <div className="bg-white rounded-lg shadow-sm p-4 mb-6">
              <h3 className="font-medium text-gray-900 mb-3">Filters</h3>
              
              {/* Archive toggle */}
              <div className="mb-4">
                <label className="flex items-center">
                  <input
                    type="checkbox"
                    checked={showArchived}
                    onChange={(e) => setShowArchived(e.target.checked)}
                    className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                  />
                  <span className="ml-2 text-sm text-gray-700">Show archived</span>
                </label>
              </div>

              {/* Categories */}
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">Category</label>
                <select
                  value={selectedCategory}
                  onChange={(e) => setSelectedCategory(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">All Categories</option>
                  {categories.map((cat) => (
                    <option key={cat.category} value={cat.category}>
                      {cat.category} ({cat.count})
                    </option>
                  ))}
                </select>
              </div>

              {/* Tags */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Tags</label>
                <select
                  value={selectedTag}
                  onChange={(e) => setSelectedTag(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">All Tags</option>
                  {tags.map((tag) => (
                    <option key={tag.tag} value={tag.tag}>
                      {tag.tag} ({tag.count})
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </aside>

          {/* Main Content */}
          <main className="flex-1">
            {loading ? (
              <div className="text-center py-12">
                <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                <p className="mt-2 text-gray-600">Loading ideas...</p>
              </div>
            ) : (
              <div className="grid gap-4">
                {filteredIdeas.length === 0 ? (
                  <div className="text-center py-12">
                    <p className="text-gray-500 text-lg">
                      {searchQuery || selectedCategory || selectedTag 
                        ? "No ideas match your search criteria" 
                        : "No ideas yet. Click 'New Idea' to get started!"}
                    </p>
                  </div>
                ) : (
                  filteredIdeas.map((idea) => (
                    <IdeaCard
                      key={idea.id}
                      idea={idea}
                      onEdit={handleEdit}
                      onArchive={handleArchive}
                    />
                  ))
                )}
              </div>
            )}
          </main>
        </div>
      </div>

      {/* Form Modal */}
      {showForm && (
        <IdeaForm
          formData={formData}
          setFormData={setFormData}
          onSubmit={handleSubmit}
          onClose={() => {
            setShowForm(false);
            setEditingIdea(null);
          }}
          isEditing={!!editingIdea}
          addTag={addTag}
          removeTag={removeTag}
          categories={categories}
        />
      )}
    </div>
  );
}

// Idea Card Component
const IdeaCard = ({ idea, onEdit, onArchive }) => {
  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className={`bg-white rounded-lg shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow ${idea.archived ? 'opacity-60' : ''}`}>
      <div className="flex justify-between items-start mb-3">
        <h3 className="text-lg font-semibold text-gray-900">{idea.title}</h3>
        <div className="flex gap-2">
          <button
            onClick={() => onEdit(idea)}
            className="text-blue-600 hover:text-blue-700 text-sm font-medium"
          >
            Edit
          </button>
          <button
            onClick={() => onArchive(idea.id, idea.archived)}
            className={`text-sm font-medium ${
              idea.archived 
                ? 'text-green-600 hover:text-green-700' 
                : 'text-red-600 hover:text-red-700'
            }`}
          >
            {idea.archived ? 'Unarchive' : 'Archive'}
          </button>
        </div>
      </div>
      
      {idea.content && (
        <p className="text-gray-700 mb-4 whitespace-pre-wrap">{idea.content}</p>
      )}
      
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
            {idea.category}
          </span>
          
          {idea.tags && idea.tags.length > 0 && (
            <div className="flex gap-1">
              {idea.tags.slice(0, 3).map((tag) => (
                <span
                  key={tag}
                  className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-gray-100 text-gray-800"
                >
                  #{tag}
                </span>
              ))}
              {idea.tags.length > 3 && (
                <span className="text-xs text-gray-500">
                  +{idea.tags.length - 3} more
                </span>
              )}
            </div>
          )}
        </div>
        
        <time className="text-sm text-gray-500">
          {formatDate(idea.updated_at)}
        </time>
      </div>
    </div>
  );
};

// Idea Form Component
const IdeaForm = ({ formData, setFormData, onSubmit, onClose, isEditing, addTag, removeTag, categories }) => {
  const [newTag, setNewTag] = useState("");

  const handleAddTag = () => {
    if (newTag.trim()) {
      addTag(newTag.trim());
      setNewTag("");
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleAddTag();
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-xl font-semibold text-gray-900">
              {isEditing ? 'Edit Idea' : 'New Idea'}
            </h2>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          <form onSubmit={onSubmit} className="space-y-6">
            {/* Title */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Title *
              </label>
              <input
                type="text"
                value={formData.title}
                onChange={(e) => setFormData(prev => ({ ...prev, title: e.target.value }))}
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Enter your idea title..."
              />
            </div>

            {/* Content */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Content
              </label>
              <textarea
                value={formData.content}
                onChange={(e) => setFormData(prev => ({ ...prev, content: e.target.value }))}
                rows={8}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Describe your idea in detail..."
              />
            </div>

            {/* Category */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Category
              </label>
              <input
                type="text"
                value={formData.category}
                onChange={(e) => setFormData(prev => ({ ...prev, category: e.target.value }))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="e.g., Business, Tech, Personal..."
                list="categories"
              />
              <datalist id="categories">
                {categories.map((cat) => (
                  <option key={cat.category} value={cat.category} />
                ))}
              </datalist>
            </div>

            {/* Tags */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Tags
              </label>
              <div className="flex gap-2 mb-2">
                <input
                  type="text"
                  value={newTag}
                  onChange={(e) => setNewTag(e.target.value)}
                  onKeyPress={handleKeyPress}
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Add a tag..."
                />
                <button
                  type="button"
                  onClick={handleAddTag}
                  className="px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200"
                >
                  Add
                </button>
              </div>
              
              {formData.tags.length > 0 && (
                <div className="flex flex-wrap gap-2">
                  {formData.tags.map((tag) => (
                    <span
                      key={tag}
                      className="inline-flex items-center px-2.5 py-0.5 rounded-full text-sm bg-blue-100 text-blue-800"
                    >
                      #{tag}
                      <button
                        type="button"
                        onClick={() => removeTag(tag)}
                        className="ml-1 text-blue-600 hover:text-blue-800"
                      >
                        ×
                      </button>
                    </span>
                  ))}
                </div>
              )}
            </div>

            {/* Buttons */}
            <div className="flex justify-end gap-3 pt-4">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
              >
                {isEditing ? 'Update Idea' : 'Save Idea'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default App;