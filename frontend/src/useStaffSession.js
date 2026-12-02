import { useCallback, useState } from 'react';
import { loginStaff } from './api';

function readSession() {
  const token = localStorage.getItem('queueiq_token');
  if (!token) return null;

  try {
    const user = JSON.parse(localStorage.getItem('queueiq_user'));
    return user?.username ? { ...user, token } : null;
  } catch {
    return null;
  }
}

export default function useStaffSession(demo) {
  const [session, setSession] = useState(readSession);
  const [username, setUsername] = useState(demo.username);
  const [password, setPassword] = useState(demo.password);
  const [loginError, setLoginError] = useState('');
  const [loading, setLoading] = useState(false);

  async function signIn(event) {
    event.preventDefault();
    if (loading) return;
    setLoading(true);
    setLoginError('');
    try {
      const { access_token: token, username: signedInUsername, role, user_id } = await loginStaff(username, password);
      const user = { username: signedInUsername, role, user_id };
      localStorage.setItem('queueiq_token', token);
      localStorage.setItem('queueiq_user', JSON.stringify(user));
      setSession({ ...user, token });
      setPassword('');
    } catch (error) {
      setLoginError(error.message || 'Login failed.');
    } finally {
      setLoading(false);
    }
  }

  const signOut = useCallback((message = '') => {
    localStorage.removeItem('queueiq_token');
    localStorage.removeItem('queueiq_user');
    setSession(null);
    setLoginError(message);
  }, []);

  return {
    session,
    signOut,
    signInProps: {
      credentials: { username, password },
      onUsername: setUsername,
      onPassword: setPassword,
      onSubmit: signIn,
      busy: loading,
      error: loginError,
      demo,
    },
  };
}
