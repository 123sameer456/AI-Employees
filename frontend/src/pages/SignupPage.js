import React, { useState } from 'react';
import { register } from '../api/auth';
import '../styles/auth.css';

export default function SignupPage({ onSignupSuccess, onGoToLogin }) {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [agencyLogo, setAgencyLogo] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const formData = new FormData();
      formData.append('username', username);
      formData.append('email', email);
      formData.append('password', password);
      if (agencyLogo) {
        formData.append('agency_logo', agencyLogo);
      }
      await register(formData);
      onSignupSuccess();
    } catch (err) {
      setError('Registration failed. Please try a different username.');
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h2>Create an Account</h2>
        {error && <p className="auth-error">{error}</p>}
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Username</label>
            <input 
              type="text" 
              value={username} onChange={e => setUsername(e.target.value)} 
              required 
            />
          </div>
          <div className="form-group">
            <label>Email</label>
            <input 
              type="email" 
              value={email} onChange={e => setEmail(e.target.value)} 
              required 
            />
          </div>
          <div className="form-group">
            <label>Password</label>
            <input 
              type="password" 
              value={password} onChange={e => setPassword(e.target.value)} 
              required 
            />
          </div>
          <div className="form-group">
            <label>Agency Logo (Optional)</label>
            <input 
              type="file" 
              accept="image/*"
              onChange={e => setAgencyLogo(e.target.files[0])} 
              style={{ border: '1px solid var(--color-border)', padding: '0.4rem', borderRadius: '8px' }}
            />
          </div>
          <button type="submit" className="auth-btn">Sign Up</button>
        </form>
        <p className="auth-link">
          Already have an account? <span onClick={onGoToLogin}>Login here</span>
        </p>
      </div>
    </div>
  );
}
