/**
 * EchoBrief — API Service Layer
 * Fetch wrapper with auth token injection, error handling, and base URL config.
 */

const API_BASE = '/api/v1';

class ApiService {
  constructor() {
    this.token = localStorage.getItem('echobrief_token');
  }

  setToken(token) {
    this.token = token;
    if (token) {
      localStorage.setItem('echobrief_token', token);
    } else {
      localStorage.removeItem('echobrief_token');
    }
  }

  getToken() {
    return this.token || localStorage.getItem('echobrief_token');
  }

  async request(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    const token = this.getToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(url, {
      ...options,
      headers,
    });

    if (response.status === 401) {
      this.setToken(null);
      window.location.href = '/login';
      throw new Error('Unauthorized');
    }

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Request failed' }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    if (response.status === 204) return null;
    return response.json();
  }

  // Auth
  async login(email, password) {
    const data = await this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    this.setToken(data.access_token);
    return data;
  }

  async register(email, name, password) {
    const data = await this.request('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, name, password }),
    });
    this.setToken(data.access_token);
    return data;
  }

  async getProfile() {
    return this.request('/auth/me');
  }

  // Meetings
  async getMeetings(skip = 0, limit = 50) {
    return this.request(`/meetings?skip=${skip}&limit=${limit}`);
  }

  async getMeeting(id) {
    return this.request(`/meetings/${id}`);
  }

  async createMeeting(data) {
    return this.request('/meetings', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async deleteMeeting(id) {
    return this.request(`/meetings/${id}`, { method: 'DELETE' });
  }

  async updateActionItem(meetingId, itemId, update) {
    return this.request(`/meetings/${meetingId}/action-items/${itemId}`, {
      method: 'PATCH',
      body: JSON.stringify(update),
    });
  }

  // Search
  async search(query, limit = 10) {
    return this.request('/search', {
      method: 'POST',
      body: JSON.stringify({ query, limit }),
    });
  }

  // Analytics
  async getAnalytics() {
    return this.request('/analytics');
  }

  // Integrations
  async postToSlack(meetingId, channel = '#general') {
    return this.request('/integrations/slack/post-summary', {
      method: 'POST',
      body: JSON.stringify({ meeting_id: meetingId, channel }),
    });
  }

  async createCalendarEvent(meetingId, actionItemId) {
    return this.request('/integrations/calendar/create-event', {
      method: 'POST',
      body: JSON.stringify({ meeting_id: meetingId, action_item_id: actionItemId }),
    });
  }
}

export const api = new ApiService();
export default api;
