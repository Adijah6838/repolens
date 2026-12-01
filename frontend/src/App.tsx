import { useState, useEffect } from 'react';
import { apiClient } from './api/client';
import './App.css';

interface Repository {
  id: number;
  name: string;
  url: string;
  default_branch: string;
}

interface Finding {
  id: number;
  rule: string;
  severity: string;
  file_path: string;
  line_number: number;
  message: string;
}

function App() {
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'));
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isRegistering, setIsRegistering] = useState(false);
  
  const [repos, setRepos] = useState<Repository[]>([]);
  const [findings, setFindings] = useState<Finding[]>([]);
  const [selectedRepo, setSelectedRepo] = useState<Repository | null>(null);
  const [error, setError] = useState('');
  
  // Create repo form state
  const [newRepoName, setNewRepoName] = useState('');
  const [newRepoUrl, setNewRepoUrl] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Fetch repos when logged in
  useEffect(() => {
    if (token) {
      apiClient.get<Repository[]>('/repositories/')
        .then(res => setRepos(res.data))
        .catch(() => setError('Failed to load repositories.'));
    }
  }, [token]);

  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    
    try {
      if (isRegistering) {
        await apiClient.post('/auth/register', { email, password });
      }
      
      const res = await apiClient.post<{ access_token: string }>('/auth/login', { email, password });
      localStorage.setItem('token', res.data.access_token);
      setToken(res.data.access_token);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Authentication failed');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setRepos([]);
    setFindings([]);
    setSelectedRepo(null);
  };

  const handleCreateRepo = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError('');
    
    try {
      await apiClient.post('/repositories/', {
        name: newRepoName,
        url: newRepoUrl,
        default_branch: 'main'
      });
      
      // Clear form
      setNewRepoName('');
      setNewRepoUrl('');
      
      // Refetch repos
      const res = await apiClient.get<Repository[]>('/repositories/');
      setRepos(res.data);
      
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create repository');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleSelectRepo = async (repo: Repository) => {
    setSelectedRepo(repo);
    setFindings([]);
    setError('');
    try {
      const res = await apiClient.get<Finding[]>(`/findings/repository/${repo.id}`);
      setFindings(res.data);
    } catch (err) {
      console.error(err);
      setError('Failed to load findings for this repository.');
    }
  };

  const getSeverityClass = (sev: string) => {
    switch (sev.toLowerCase()) {
      case 'critical': return 'sev-critical';
      case 'high': return 'sev-high';
      case 'medium': return 'sev-medium';
      case 'low': return 'sev-low';
      default: return 'sev-info';
    }
  };

  if (!token) {
    return (
      <div className="auth-container">
        <div className="auth-box">
          <h1>RepoLens</h1>
          <h2>{isRegistering ? 'Create Account' : 'Sign In'}</h2>
          {error && <p className="error">{error}</p>}
          <form onSubmit={handleAuth}>
            <input type="email" placeholder="Email" value={email} onChange={e => setEmail(e.target.value)} required />
            <input type="password" placeholder="Password" value={password} onChange={e => setPassword(e.target.value)} required />
            <button type="submit">{isRegistering ? 'Register' : 'Login'}</button>
          </form>
          <p className="toggle" onClick={() => setIsRegistering(!isRegistering)}>
            {isRegistering ? 'Already have an account? Sign in' : 'Need an account? Register'}
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <h1>RepoLens</h1>
        <button onClick={() => setSelectedRepo(null)} className={`nav-link ${!selectedRepo ? 'active' : ''}`}>
          Dashboard
        </button>
        <button onClick={handleLogout} className="logout-btn">Logout</button>
      </aside>
      
      <main className="main-content">
        <header className="header">
          <h2>{selectedRepo ? `Findings: ${selectedRepo.name}` : 'Your Repositories'}</h2>
          {selectedRepo && (
            <button onClick={() => setSelectedRepo(null)} className="back-btn">
              &larr; Back to Repositories
            </button>
          )}
        </header>
        
        {error && <p className="error">{error}</p>}

        {!selectedRepo ? (
          <>
            {/* CREATE REPO FORM */}
            <div className="create-repo-card">
              <h3>Analyze a New Repository</h3>
              <form onSubmit={handleCreateRepo} className="create-repo-form">
                <input 
                  type="text" 
                  placeholder="Repository Name (e.g., my-project)" 
                  value={newRepoName}
                  onChange={e => setNewRepoName(e.target.value)}
                  required 
                />
                <input 
                  type="url" 
                  placeholder="Git URL (https://github.com/user/repo.git)" 
                  value={newRepoUrl}
                  onChange={e => setNewRepoUrl(e.target.value)}
                  required 
                />
                <button type="submit" disabled={isSubmitting}>
                  {isSubmitting ? 'Submitting...' : 'Analyze Repo'}
                </button>
              </form>
            </div>

            {/* REPO LIST */}
            <div className="repo-grid">
              {repos.map(repo => (
                <div key={repo.id} className="repo-card" onClick={() => handleSelectRepo(repo)}>
                  <h3>{repo.name}</h3>
                  <p>{repo.url}</p>
                  <span className="branch">{repo.default_branch}</span>
                </div>
              ))}
            </div>
          </>
        ) : (
          <div className="findings-container">
            {findings.length === 0 ? (
              <p className="empty-state">No findings yet. Analysis might still be running.</p>
            ) : (
              <table className="findings-table">
                <thead>
                  <tr>
                    <th>Severity</th>
                    <th>Rule</th>
                    <th>File</th>
                    <th>Line</th>
                    <th>Message</th>
                  </tr>
                </thead>
                <tbody>
                  {findings.map(f => (
                    <tr key={f.id}>
                      <td><span className={`badge ${getSeverityClass(f.severity)}`}>{f.severity.toUpperCase()}</span></td>
                      <td>{f.rule}</td>
                      <td className="file-path">{f.file_path}</td>
                      <td>{f.line_number}</td>
                      <td>{f.message}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
