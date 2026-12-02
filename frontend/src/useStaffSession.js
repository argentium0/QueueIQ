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

export default function useStaffSession(demo, allowedRoles = ['operator', 'admin']) {
  const [rawSession, setRawSession] = useState(readSession);
  const [username, setUsername] = useState(demo.username);
  const [password, setPassword] = useState(demo.password);
  const [loginError, setLoginError] = useState('');
  const [loading, setLoading] = useState(false);

  const hasRequiredRole = Boolean(
    rawSession && (!rawSession.role || allowedRoles.includes(rawSession.role))
  );
  const session = hasRequiredRole ? rawSession : null;
  const roleMismatchMessage = rawSession && !hasRequiredRole
    ? `Currently signed in as "${rawSession.username}" (${rawSession.role}). Sign in with an authorized account to continue.`
    : '';

  async function signIn(event) {
    event.preventDefault();
    if (loading) return;
    setLoading(true);
    setLoginError('');
    try {
      const { access_token: token, username: signedInUsername, role, user_id } = await loginStaff(username.trim(), password);
      if (role && !allowedRoles.includes(role)) {
        setLoginError(`Account "${signedInUsername}" (${role}) does not have access to this portal.`);
        return;
      }
      const user = { username: signedInUsername, role, user_id };
      localStorage.setItem('queueiq_token', token);
      localStorage.setItem('queueiq_user', JSON.stringify(user));
      setRawSession({ ...user, token });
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
    setRawSession(null);
    setUsername(demo.username);
    setPassword(demo.password);
    setLoginError(message);
  }, [demo.username, demo.password]);

  return {
    session,
    signOut,
    signInProps: {
      credentials: { username, password },
      onUsername: setUsername,
      onPassword: setPassword,
      onSubmit: signIn,
      busy: loading,
      error: loginError || roleMismatchMessage,
      demo,
    },
  };
}
